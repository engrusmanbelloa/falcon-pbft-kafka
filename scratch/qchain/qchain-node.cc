#include "qchain-node.h"

#include "ns3/log.h"
#include "ns3/socket-factory.h"
#include "ns3/udp-socket-factory.h"
#include "ns3/inet-socket-address.h"
#include "ns3/uinteger.h"
#include "ns3/string.h"
#include "ns3/double.h"
#include "ns3/simulator.h"
#include "ns3/packet.h"
#include "ns3/seq-ts-header.h"
#include "ns3/boolean.h"

#include <sstream>
#include <fstream>
#include <iomanip>
#include <numeric>
#include <algorithm>
#include <set>
#include <cmath>
#include <openssl/sha.h>
#include <openssl/evp.h>
#include <zstd.h>
#include "ns3/integer.h"

namespace ns3 {

NS_LOG_COMPONENT_DEFINE("QChainNode");
NS_OBJECT_ENSURE_REGISTERED(QChainNode);

// Per-node step guards — prevent duplicate Prepare/Commit votes within one consensus round
static std::map<uint32_t, std::set<std::string>> localHasPrepared;
static std::map<uint32_t, std::set<std::string>> localHasCommitted;
static uint64_t g_kafkaOffset = 0;

bool Transaction::s_binarySig = false;

// Measurement only (not protocol state): exact time t3 at which the primary
// proposed each block, keyed by block hash. block.timestamp carries the same
// instant but is serialised with 6 significant digits (~1 ms resolution at
// t > 100 s), too coarse for finality of a few ms.
static std::map<std::string, double> g_proposalTime;

/* =========================================================
 * TYPE ID
 * ========================================================= */
TypeId QChainNode::GetTypeId(void)
{
    static TypeId tid =
        TypeId("ns3::QChainNode")
            .SetParent<Application>()
            .SetGroupName("Applications")
            .AddConstructor<QChainNode>()

            .AddAttribute("Port",
                          "Listening port",
                          UintegerValue(5000),
                          MakeUintegerAccessor(&QChainNode::m_port),
                          MakeUintegerChecker<uint16_t>())

            .AddAttribute("RoundInterval",
                          "PBFT consensus round interval",
                          TimeValue(Seconds(0.5)),
                          MakeTimeAccessor(&QChainNode::m_roundInterval),
                          MakeTimeChecker())

            .AddAttribute("TransactionsPerRound",
                          "Max transactions per block (Kafka batch size)",
                          UintegerValue(100),
                          MakeUintegerAccessor(&QChainNode::m_transactionsPerRound),
                          MakeUintegerChecker<uint32_t>())

            .AddAttribute("MaxMempoolSize",
                          "Max transactions held in pool before eviction",
                          UintegerValue(50000),
                          MakeUintegerAccessor(&QChainNode::m_maxMempoolSize),
                          MakeUintegerChecker<uint32_t>())

            .AddAttribute("ClearMempool",
                          "Flush stale txs from pool after each round",
                          BooleanValue(true),
                          MakeBooleanAccessor(&QChainNode::m_clearMempool),
                          MakeBooleanChecker())

            .AddAttribute("OutputFile",
                          "CSV output filename",
                          StringValue("pbft_benchmark_data.csv"),
                          MakeStringAccessor(&QChainNode::m_outputFile),
                          MakeStringChecker())

            .AddAttribute("GossipFanout",
                          "Number of random peers to gossip each tx to (0 = disabled)",
                          UintegerValue(3),
                          MakeUintegerAccessor(&QChainNode::m_gossipFanout),
                          MakeUintegerChecker<uint32_t>())
            
            .AddAttribute("UseFalcon",
                            "Use Falcon-512 instead of ECDSA",
                            BooleanValue(true),
                            MakeBooleanAccessor(&QChainNode::m_useFalcon),
                            MakeBooleanChecker())

            .AddAttribute("QuantumAttackActive",
                            "Simulate Shor's algorithm breaking ECDSA",
                            BooleanValue(false),
                            MakeBooleanAccessor(&QChainNode::m_quantumAttackActive),
                            MakeBooleanChecker())

            .AddAttribute("QuantumAttackTime",
              "Simulation time (s) at which Shor's attack activates (0 = never)",
              DoubleValue(0.0),
              MakeDoubleAccessor(&QChainNode::m_quantumAttackTime),
              MakeDoubleChecker<double>())

            .AddAttribute("SampleInterval",
                        "Interval (s) between TPS samples for time-series output",
                        DoubleValue(30.0),
                        MakeDoubleAccessor(&QChainNode::m_sampleInterval),
                        MakeDoubleChecker<double>())
            
            .AddAttribute("ZstdLevel", "Zstd compression level (1-19)",
                        UintegerValue(3),
                        MakeIntegerAccessor(&QChainNode::m_zstdLevel),
                        MakeIntegerChecker<int>(1, 19))

            .AddAttribute("AttackOutputFile",
                        "CSV file for quantum-attack time series",
                        StringValue("quantum_attack_timeseries.csv"),
                        MakeStringAccessor(&QChainNode::m_attackOutputFile),
                        MakeStringChecker())

            // ---- Eligibility-filtered primary selection (Section 3.4.1.6) ----
            .AddAttribute("Eligibility",
                        "Use eligibility-filtered primary selection (Eq 3.24); "
                        "false = plain round robin (Eq 3.9)",
                        BooleanValue(false),
                        MakeBooleanAccessor(&QChainNode::m_eligibility),
                        MakeBooleanChecker())
            .AddAttribute("EligW", "Sliding window W in rounds",
                        UintegerValue(50),
                        MakeUintegerAccessor(&QChainNode::m_eligW),
                        MakeUintegerChecker<uint32_t>(1))
            .AddAttribute("EligTheta", "Fault-score threshold theta (Eq 3.27)",
                        DoubleValue(0.5),
                        MakeDoubleAccessor(&QChainNode::m_eligTheta),
                        MakeDoubleChecker<double>())
            .AddAttribute("EligW1", "Weight w1 of invalid proposals I(v) (Eq 3.26)",
                        DoubleValue(1.0),
                        MakeDoubleAccessor(&QChainNode::m_eligW1),
                        MakeDoubleChecker<double>())
            .AddAttribute("EligW2", "Weight w2 of conflicting votes C(v) (Eq 3.26)",
                        DoubleValue(3.0),
                        MakeDoubleAccessor(&QChainNode::m_eligW2),
                        MakeDoubleChecker<double>())
            .AddAttribute("EligW3", "Weight w3 of missed proposals M(v) (Eq 3.26)",
                        DoubleValue(1.0),
                        MakeDoubleAccessor(&QChainNode::m_eligW3),
                        MakeDoubleChecker<double>())
            .AddAttribute("EligK", "Exclusion length K in rounds (Eq 3.24b)",
                        UintegerValue(50),
                        MakeUintegerAccessor(&QChainNode::m_eligK),
                        MakeUintegerChecker<uint32_t>())
            .AddAttribute("EligLmin", "Minimum success ratio Lmin (Eq 3.29)",
                        DoubleValue(0.6),
                        MakeDoubleAccessor(&QChainNode::m_eligLmin),
                        MakeDoubleChecker<double>(0.0, 1.0))
            .AddAttribute("EligAlpha", "Proposal deadline factor alpha (Eq 3.25)",
                        DoubleValue(0.5),
                        MakeDoubleAccessor(&QChainNode::m_eligAlpha),
                        MakeDoubleChecker<double>(0.0))
            .AddAttribute("ByzantineMode",
                        "Byzantine behaviour: tamper | withhold | equivocate",
                        StringValue("tamper"),
                        MakeStringAccessor(&QChainNode::m_byzMode),
                        MakeStringChecker())
            .AddAttribute("RoundLogFile", "Per-round CSV (empty = off)",
                        StringValue(""),
                        MakeStringAccessor(&QChainNode::m_roundLogFile),
                        MakeStringChecker())
            .AddAttribute("HashLogFile", "Per-node per-round E(r) hash CSV (empty = off)",
                        StringValue(""),
                        MakeStringAccessor(&QChainNode::m_hashLogFile),
                        MakeStringChecker())
            .AddAttribute("Fragmentation",
                        "Split messages larger than the 65,507-byte UDP limit "
                        "into numbered fragments (false = such sends fail, as before)",
                        BooleanValue(true),
                        MakeBooleanAccessor(&QChainNode::m_fragmentation),
                        MakeBooleanChecker())
            .AddAttribute("FullSignatures",
                        "Every transaction (incl. Kafka padding) carries a binary "
                        "signature of the scheme under test; replicas verify each one",
                        BooleanValue(false),
                        MakeBooleanAccessor(&QChainNode::m_fullSigs),
                        MakeBooleanChecker())
            .AddAttribute("PropColumns",
                        "Append finality_prop, tps_prop, latency_prop (proposal-"
                        "anchored) to the per-block CSV",
                        BooleanValue(false),
                        MakeBooleanAccessor(&QChainNode::m_propCols),
                        MakeBooleanChecker())
            .AddAttribute("PacingRate",
                        "Sender pacing rate for fragments (bit/s): 80% of the "
                        "100 Mbit/s link, leaving room for votes and gossip",
                        DoubleValue(80e6),
                        MakeDoubleAccessor(&QChainNode::m_pacingBps),
                        MakeDoubleChecker<double>(1.0));

    return tid;
}

/* =========================================================
 * CONSTRUCTOR
 * ========================================================= */
QChainNode::QChainNode()
    : m_nodeId(0),
      m_nodeType(NODE_NORMAL),
      m_isMalicious(false),
      m_totalNodes(0),
      m_port(5000),
      m_viewNumber(0),
      m_primaryNode(0),
      m_transactionsPerRound(100),
      m_maxMempoolSize(50000),
      m_clearMempool(true),
      m_gossipFanout(3),
      m_outputFile("pbft_benchmark_data.csv"),
      m_useFalcon(true),
      m_quantumAttackActive(false),
      m_quantumAttackTime(0.0),
      m_sampleInterval(30.0),
      m_txCommittedWindow(0),
      m_windowStart(0.0),
      m_attackOutputFile("quantum_attack_timeseries.csv"),
      m_cryptoSignDelay(0.0),
      m_cryptoVerifyDelay(0.0),
      m_zstdLevel(3)

      
{
    m_rand = CreateObject<UniformRandomVariable>();

    // Eligibility state (set in the body so the initialiser-list order
    // is not disturbed). Parameter defaults come from the attributes.
    m_eligibility     = false;
    m_eligW           = 50;
    m_eligTheta       = 0.5;
    m_eligW1          = 1.0;
    m_eligW2          = 3.0;
    m_eligW3          = 1.0;
    m_eligK           = 50;
    m_eligLmin        = 0.6;
    m_eligAlpha       = 0.5;
    m_roundStart      = 0.0;
    m_roundOpen       = false;
    m_curInvalid      = false;
    m_curValidOnTime  = false;
    m_chainLenAtStart = 0;
    m_curCommitCert   = false;
    m_curFinality     = 0.0;
    m_curTps          = 0.0;
    m_roundsClosed    = 0;
    m_roundsCommitted = 0;
    m_sumFinality     = 0.0;
    m_sumTps          = 0.0;
    m_prevHashRejects = 0;
    m_outOfTurnRejects = 0;
    m_byzMode         = "tamper";
    m_fragmentation   = true;
    m_fullSigs        = false;
    m_propCols        = false;
    m_pacingBps       = 80e6;
    m_nextFragSend    = Seconds(0);
    m_fragMsgSeq      = 0;
}

QChainNode::~QChainNode() {}

/* =========================================================
 * BASIC SETTERS / GETTERS
 * ========================================================= */
void QChainNode::SetNodeId(uint32_t id)       { m_nodeId = id; }
void QChainNode::SetNodeType(NodeType type)    { m_nodeType = type; }
void QChainNode::SetMalicious(bool m)          { m_isMalicious = m; }
void QChainNode::SetTotalNodes(uint32_t total) { m_totalNodes = total; }
uint32_t QChainNode::GetNodeId() const         { return m_nodeId; }
NodeStats QChainNode::GetStats() const         { return m_stats; }

void QChainNode::SetupPeer(uint32_t peerId, Ipv4Address address)
{
    m_peers[peerId] = address;
}

/* =========================================================
 * START / STOP
 * ========================================================= */
void QChainNode::StartApplication()
{
    m_socket = Socket::CreateSocket(GetNode(),
                                    ns3::UdpSocketFactory::GetTypeId());
    InetSocketAddress local(Ipv4Address::GetAny(), m_port);
    
    m_socket->Bind(local);
    m_socket->SetRecvCallback(MakeCallback(&QChainNode::HandleRead, this));

    m_socket->SetAttribute("RcvBufSize", UintegerValue(100000000));

    // Signature wire format: one setting for the whole run (all nodes share
    // the FullSignatures attribute value).
    Transaction::s_binarySig = m_fullSigs;

    NS_LOG_INFO("QChainNode " << m_nodeId << " started");

    // All nodes generate transactions independently — gossip spreads them
    // to the primary so the primary's pool reflects the whole network's load.
    // Generation rate: Uniform(0.1, 0.3)s per tx per node.
    // At 20 nodes × ~5 tx/s avg = ~100 tx/s network-wide.
    // With gossipFanout=3, each tx reaches 3 random peers = ~300 gossip
    // packets/s total — manageable on 100Mbps CSMA.
    m_transactionEvent =
        Simulator::Schedule(Seconds(1.0),
                            &QChainNode::GenerateTransaction,
                            this);

    // First consensus round starts after one full roundInterval
    m_roundEvent =
        Simulator::Schedule(m_roundInterval,
                            &QChainNode::StartConsensusRound,
                            this);
    
    // Schedule Shor's-algorithm attack activation
    if (m_quantumAttackTime > 0.0)
    {
        double now   = Simulator::Now().GetSeconds();
        double delay = m_quantumAttackTime - now;
        if (delay > 0.0)
            Simulator::Schedule(Seconds(delay),
                                &QChainNode::ActivateQuantumAttack, this);
    }

    // Periodic TPS sampling — only the highest-id node writes, guaranteed honest
    m_windowStart = Simulator::Now().GetSeconds();
    if (m_nodeId == m_totalNodes - 1)
        m_metricsEvent = Simulator::Schedule(Seconds(m_sampleInterval),
                                            &QChainNode::SampleMetrics, this);
}

void QChainNode::StopApplication()
{
    if (m_socket) m_socket->Close();
    Simulator::Cancel(m_roundEvent);
    Simulator::Cancel(m_transactionEvent);
    NS_LOG_INFO("Node " << m_nodeId << " stopped");
}

/* =========================================================
 * Quantum attack (SHA-256 mock)
 * Models Falcon-512 energy cost (5 µWh per sign operation).
 * ========================================================= */

void QChainNode::ActivateQuantumAttack()
{
    m_quantumAttackActive = true;
    NS_LOG_UNCOND("t=" << Simulator::Now().GetSeconds()
                  << "s  Node " << m_nodeId
                  << ": Shor's algorithm attack ACTIVATED ("
                  << (m_useFalcon ? "Falcon-512 — resilient"
                                  : "ECDSA — compromised") << ")");
}

void QChainNode::SampleMetrics()
{
    double now      = Simulator::Now().GetSeconds();
    double window   = now - m_windowStart;
    double tps      = (window > 0.0) ? (m_txCommittedWindow / window) : 0.0;

    std::ofstream f(m_attackOutputFile, std::ios_base::app);
    f << now << ","
      << tps << ","
      << (m_useFalcon ? "falcon" : "ecdsa") << ","
      << (m_quantumAttackActive ? 1 : 0) << "\n";
    f.close();

    m_txCommittedWindow = 0;
    m_windowStart       = now;

    m_metricsEvent = Simulator::Schedule(Seconds(m_sampleInterval),
                                         &QChainNode::SampleMetrics, this);
}
/* =========================================================
 * SIGNATURE GENERATION (Falcon vs ECDSA Toggle)
 * ========================================================= */

/* =========================================================
 * SIGNATURE SURROGATE EXPANSION
 *
 * Expands a 32-byte SHA-256 digest into a high-entropy byte string of the
 * target length by iterated hashing (counter-mode KDF construction).
 *
 * Rationale: real Falcon-512 signatures are compact, near-uniform encodings
 * of lattice points and are effectively incompressible. Padding a digest with
 * a repeated character would make the surrogate highly compressible and would
 * inflate every measured compression ratio. Iterated hashing reproduces the
 * incompressibility of the real signature while remaining deterministic, so
 * verification by recomputation still holds.
 *
 * Output is hex-encoded (2 chars per byte) because the block and transaction
 * serialisers are delimiter-based ('|' and '\n') and raw bytes would collide
 * with the delimiters. The modelled signature length is the byte length;
 * see Section 2.3.2.5 for the on-wire accounting.
 * ========================================================= */
static std::string ExpandSignature(const std::string& seed, size_t targetBytes,
                                   bool hexEncode = true)
{
    std::string raw;
    raw.reserve(targetBytes);

    uint32_t counter = 0;
    while (raw.size() < targetBytes)
    {
        std::string input = seed + "|" + std::to_string(counter++);

        uint8_t h[SHA256_DIGEST_LENGTH];
        SHA256_CTX c;
        SHA256_Init(&c);
        SHA256_Update(&c, input.c_str(), input.size());
        SHA256_Final(h, &c);

        size_t take = std::min<size_t>(SHA256_DIGEST_LENGTH,
                                       targetBytes - raw.size());
        raw.append(reinterpret_cast<char*>(h), take);
    }

    // FullSignatures: raw bytes; the serialiser length-prefixes them.
    if (!hexEncode)
        return raw;

    // Hex-encode so the result is delimiter-safe
    std::stringstream out;
    for (unsigned char ch : raw)
        out << std::hex << std::setw(2) << std::setfill('0') << (int)ch;
    return out.str();
}

/* =========================================================
 * SIGNATURE GENERATION (Falcon-512 vs ECDSA surrogate)
 *
 * Falcon-512 : 666-byte signature, 5 uWh per sign
 * ECDSA      :  64-byte signature, 1 uWh per sign
 *
 * Both branches derive the signature deterministically from `data`, so
 * verification by recomputation detects any modification of the signed
 * content (Equation 3.6).
 * ========================================================= */
std::string QChainNode::GenerateFalconSignature(const std::string& data,
                                                bool chargeEnergy)
{
    // Digest of the signed content
    uint8_t hash[SHA256_DIGEST_LENGTH];
    SHA256_CTX ctx;
    SHA256_Init(&ctx);
    SHA256_Update(&ctx, data.c_str(), data.size());
    SHA256_Final(hash, &ctx);

    std::stringstream ss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; i++)
        ss << std::hex << std::setw(2) << std::setfill('0') << (int)hash[i];
    std::string digest = ss.str();

    if (m_useFalcon)
    {
        if (chargeEnergy)
            m_stats.energyConsumed += kFalconSignEnergy;  // 5 uWh
        return ExpandSignature("FALCON512|" + digest, kFalconSigBytes, !m_fullSigs);
    }
    else
    {
        if (chargeEnergy)
            m_stats.energyConsumed += kEcdsaSignEnergy;   // 1 uWh
        return ExpandSignature("ECDSA|" + digest, kEcdsaSigBytes, !m_fullSigs);
    }
}
/* =========================================================
 * SIGNATURE VERIFICATION & QUANTUM ATTACK LOGIC
 * ========================================================= */
bool QChainNode::VerifyFalconSignature(const std::string& data,
                                       const std::string& signature)
{
    // Shor's algorithm: ECDSA signatures become forgeable and are rejected
    if (m_quantumAttackActive && !m_useFalcon)
        return false;

    uint8_t hash[SHA256_DIGEST_LENGTH];
    SHA256_CTX ctx;
    SHA256_Init(&ctx);
    SHA256_Update(&ctx, data.c_str(), data.size());
    SHA256_Final(hash, &ctx);

    std::stringstream ss;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; i++)
        ss << std::hex << std::setw(2) << std::setfill('0') << (int)hash[i];
    std::string digest = ss.str();

    std::string expected = m_useFalcon
        ? ExpandSignature("FALCON512|" + digest, kFalconSigBytes, !m_fullSigs)
        : ExpandSignature("ECDSA|" + digest, kEcdsaSigBytes, !m_fullSigs);

    return expected == signature;   // no signing energy charged
}

/* Data a transaction signature covers. Legacy: the payload (unchanged).
 * FullSignatures: txId|payload, so that two transactions with the same
 * payload (Kafka padding repeats its payload strings every round) still get
 * distinct signatures. */
std::string QChainNode::TxSignData(const Transaction& tx) const
{
    if (!m_fullSigs)
        return tx.payload;
    return std::to_string(tx.txId) + "|" + tx.payload;
}

/* =========================================================
 * TRANSACTION GENERATION + GOSSIP
 *
 * Design:
 *   Each node generates telecom txs at ~5 tx/s (Uniform 0.1–0.3s).
 *   tx.timestamp is set HERE — this is t₁, the user submission time.
 *   The tx is pushed to local pool AND gossiped to gossipFanout random
 *   peers so the primary's pool fills from the whole network.
 *
 * Gossip fanout = 3 (configurable via --gossipFanout):
 *   Each tx reaches 3 random peers. Those peers do NOT re-gossip
 *   (no epidemic flooding) — single-hop only, to prevent the broadcast
 *   storm that caused sim slowdown previously.
 *
 * With 20 nodes × 5 tx/s × 3 gossip peers = 300 MSG_TRANSACTION/s.
 * Each MSG_TRANSACTION is ~200 bytes. Total gossip bandwidth:
 *   300 × 200 × 8 = 480 Kbps — well within 100Mbps CSMA capacity.
 * ========================================================= */
void QChainNode::GenerateTransaction()
{
    Transaction tx;
    tx.txId      = Simulator::Now().GetNanoSeconds();
    tx.offset    = g_kafkaOffset++;
    tx.senderId  = m_nodeId;
    tx.timestamp = Simulator::Now().GetSeconds(); // t₁: user submission time

    // Realistic 5G telecom transaction types
    std::string telecomTypes[] = {
        "5G_SLICE_ALLOC_",
        "SLA_AUDIT_",
        "BSS_BILLING_UPDATE_",
        "AUTH_HANDOVER_"
    };
    tx.payload   = telecomTypes[m_rand->GetInteger(0, 3)]
                   + std::to_string(tx.txId % 10000);
    tx.signature = GenerateFalconSignature(TxSignData(tx));

    // Push to local pool
    m_transactionPool.push(tx);
    m_stats.transactionsGenerated++;

    // Evict oldest if pool is full
    while (m_transactionPool.size() > m_maxMempoolSize)
        m_transactionPool.pop();

    // GOSSIP: send to gossipFanout random peers (single-hop, no re-gossip).
    // This gives the primary access to the whole network's tx pool.
    // gossipFanout=0 disables gossip (falls back to local-pool-only mode).
    if (m_gossipFanout > 0 && !m_peers.empty())
    {
        // Build shuffled peer list for random selection
        std::vector<uint32_t> peerIds;
        peerIds.reserve(m_peers.size());
        for (auto& p : m_peers)
            peerIds.push_back(p.first);

        // Deterministic shuffle seeded by txId — reproducible across runs
        std::mt19937 rng(tx.txId);
        std::shuffle(peerIds.begin(), peerIds.end(), rng);

        uint32_t fanout = std::min(m_gossipFanout, (uint32_t)peerIds.size());
        std::string serialized = tx.Serialize();
        for (uint32_t i = 0; i < fanout; i++)
            SendTo(peerIds[i], MSG_TRANSACTION, serialized);
    }

    // Generation rate: Uniform(0.1, 0.3)s → ~5 tx/s per node
    // This fills the primary's pool via gossip fast enough to supply
    // txCount=100 within roundInterval=0.5s:
    //   20 nodes × 5 tx/s × 0.5s = 50 natural tx/round
    //   Kafka padding fills the remaining txCount-50 as pre-buffered batch
    Simulator::Schedule(Seconds(m_rand->GetValue(0.1, 0.3)),
                        &QChainNode::GenerateTransaction,
                        this);
}

/* =========================================================
 * KAFKA ORDERING
 *
 * Design: Two-phase fill strategy
 *
 * Phase 1 — Natural fill (gossip-sourced txs):
 *   Pull all available txs from m_transactionPool up to txCount.
 *   These are real txs generated by all nodes and delivered via gossip.
 *   Their tx.timestamp was set at GenerateTransaction() — correct t₁.
 *
 * Phase 2 — Kafka padding (pre-buffered telecom batch):
 *   If pool didn't have enough txs to reach txCount, pad with synthetic
 *   Kafka batch txs. In production, Kafka continuously buffers SLA records,
 *   billing events, and slice allocations and delivers exactly txCount
 *   txs at each round boundary. The padding models this Kafka delivery.
 *   Padding txs get tx.timestamp = Simulator::Now() = t₁ = t₂ = t₃ for
 *   them, so their kafkaLatency contribution = 0 (they were pre-buffered
 *   and available immediately). This is correct: Kafka batch txs have
 *   zero queue wait because Kafka delivers them exactly when needed.
 *
 * Replica flush:
 *   Non-primary nodes flush their pool every round so txs never age
 *   more than one roundInterval (0.5s). This bounds kafkaLatency to
 *   max 0.5s for gossip-sourced txs.
 * ========================================================= */
void QChainNode::OrderTransactions()
{
    // uint32_t count = 0;

    // // --- Phase 1: Natural fill from gossip-enriched pool ---
    // while (!m_transactionPool.empty() && count < m_transactionsPerRound)
    // {
    //     m_orderedTransactions.push_back(m_transactionPool.front());
    //     m_transactionPool.pop();
    //     count++;
    // }

    // // Clear remaining pool so stale txs don't age into next round
    // if (m_clearMempool)
    // {
    //     std::queue<Transaction> empty;
    //     std::swap(m_transactionPool, empty);
    // }

    uint32_t count = 0;

    // --- Phase 1: Kafka-ordered fill from gossip-enriched pool ---
    // Drain the pool, impose the total order of Equation 2.14 by sorting on
    // Kafka offset, then take the lowest-offset transactions. Sorting makes
    // batch composition independent of gossip arrival order, so any two nodes
    // holding the same transactions order them identically.
    std::vector<Transaction> avail;
    avail.reserve(m_transactionPool.size());
    while (!m_transactionPool.empty())
    {
        avail.push_back(m_transactionPool.front());
        m_transactionPool.pop();
    }

    std::sort(avail.begin(), avail.end(),
              [](const Transaction& a, const Transaction& b)
              { return a.offset < b.offset; });

    for (const auto& tx : avail)
    {
        if (count < m_transactionsPerRound)
        {
            m_orderedTransactions.push_back(tx);
            count++;
        }
        else if (!m_clearMempool)
        {
            // Retention policy: unselected transactions keep their offsets and
            // are eligible in a subsequent round (Theorem 2, liveness).
            m_transactionPool.push(tx);
        }
        // else: flushed — see Section 2.3.2.5(iv)
    }

    // --- Phase 2: Kafka padding ---
    // Fill any remaining slots up to txCount with Kafka pre-buffered batch.
    // This models Kafka delivering telecom events (SLA audits, BSS billing,
    // slice allocations) that have already been validated upstream.
    // These txs are stamped NOW — they arrive from Kafka at this instant.
    while (count < m_transactionsPerRound)
    {
        Transaction tx;
        tx.txId      = Simulator::Now().GetNanoSeconds() + count;
        tx.offset    = g_kafkaOffset++; 
        tx.senderId  = m_nodeId;
        tx.timestamp = Simulator::Now().GetSeconds(); // Kafka delivery time = t₁ for batch txs

        std::string kafkaTypes[] = {
            "KAFKA_SLA_RECORD_",
            "KAFKA_BILLING_EVENT_",
            "KAFKA_SLICE_AUDIT_",
            "KAFKA_HANDOVER_LOG_"
        };
        tx.payload   = kafkaTypes[count % 4] + std::to_string(count);
        // FullSignatures: the Kafka record carries a signature of the scheme
        // under test, made upstream by its producer (so no signing energy is
        // charged to this node; the per-block energy formula already counts
        // one signature per transaction). Legacy: an unsigned marker.
        tx.signature = m_fullSigs
                       ? GenerateFalconSignature(TxSignData(tx), false)
                       : std::string("KAFKA_PRE_VALIDATED");
        m_orderedTransactions.push_back(tx);
        count++;
    }

    NS_LOG_INFO("Node " << m_nodeId << " ordered " << count
                << " txs (" << count << " total, Kafka padded to " 
                << m_transactionsPerRound << ")");
}

/* =========================================================
 * PRIMARY SELECTION
 * Round-robin: primary = view_number mod total_nodes (Equation 2.6).
 * Byzantine nodes are NOT skipped — rotation is unconditional. A Byzantine
 * primary may propose, but cannot finalise without the honest quorum of
 * floor(2n/3)+1 = 14 votes, so safety holds without special-casing.
 * ========================================================= */
void QChainNode::SelectPrimary()
{
    uint32_t totalNodes = m_peers.size() + 1;

    if (!m_eligibility)
    {
        // Equation 3.9, unchanged: plain round robin over all of N.
        m_primaryNode = m_viewNumber % totalNodes;
    }
    else
    {
        // Equation 3.24. E holds the eligible ids in ascending order, so the
        // position of node i in E equals k_i, the number of eligible nodes
        // with a smaller id. "The eligible node with k_i == r mod |E(r)|" is
        // therefore simply E[r mod |E(r)|]. When nobody is excluded E = N
        // and this is identical to Equation 3.9.
        std::vector<uint32_t> E;
        for (uint32_t v = 0; v < totalNodes; ++v)
            if (m_excluded.count(v) == 0)
                E.push_back(v);
        m_primaryNode = E[m_viewNumber % E.size()];
    }

    if (m_primaryNode == m_nodeId)
        m_nodeType = NODE_PRIMARY;
    else
        m_nodeType = NODE_REPLICA;
    
    NS_LOG_INFO("Node " << m_nodeId << " view=" << m_viewNumber
                << " totalNodes=" << totalNodes
                << " primary=" << m_primaryNode
                << " peers=" << m_peers.size());
}

/* =========================================================
 * ELIGIBILITY-FILTERED PRIMARY SELECTION  (Section 3.4.1.6)
 *
 * Every node runs this independently on its own observations. Because
 * all honest nodes see the same Pre-Prepare, the same votes and the same
 * commit outcome in every round, they build the same window and hence the
 * same E(r). This is checked at run time (CheckEligibleSetAgreement).
 *
 * The bookkeeping runs in both modes so the per-round log is comparable;
 * only ComputeEligibleSet() / SelectPrimary() act on it, and only when
 * Eligibility=true.
 * ========================================================= */

// E(r) hash reported by the first honest node to reach round r; every
// other honest node must report the same value (requirement 8).
static std::map<uint64_t, std::string> g_honestEHash;
static uint64_t g_eHashChecks = 0;

static std::string Sha256Hex16(const std::string& s)
{
    // EVP_Digest is the non-deprecated OpenSSL 3 one-shot SHA-256.
    unsigned char h[EVP_MAX_MD_SIZE];
    unsigned int  len = 0;
    EVP_Digest(s.data(), s.size(), h, &len, EVP_sha256(), nullptr);
    std::stringstream out;
    for (int i = 0; i < 8; i++)   // first 8 bytes = 16 hex chars
        out << std::hex << std::setw(2) << std::setfill('0') << (int)h[i];
    return out.str();
}

void QChainNode::OpenRound()
{
    m_roundStart      = Simulator::Now().GetSeconds();  // t_start(r)
    m_roundOpen       = true;
    m_curInvalid      = false;
    m_curValidOnTime  = false;
    m_chainLenAtStart = m_blockchain.size();
    m_curFinality     = 0.0;
    m_curTps          = 0.0;
    m_curConflicts.clear();
    m_curVoteDigest.clear();
    m_curPrepSenders.clear();
    m_curCommitSenders.clear();
    m_curCommitCert   = false;
}

void QChainNode::CloseRound()
{
    m_roundOpen = false;

    RoundRecord rec;
    rec.round           = m_viewNumber;
    rec.primary         = m_primaryNode;   // known from the schedule
    rec.invalidProposal = m_curInvalid;
    // M(v): no valid Pre-Prepare by T_deadline (Eq 3.25). An invalid proposal
    // is already charged to I(v), so it is not charged again to M(v): each
    // fault is counted in exactly one category.
    rec.missedProposal  = !m_curInvalid && !m_curValidOnTime;
    // Success for L(v) is judged by the Commit quorum certificate, not by
    // whether this node appended the block: in the simulator a node can miss
    // the Pre-Prepare (ARP warm-up drops fragments) yet see the same 14
    // Commit votes as everyone else. Judging by the certificate keeps the
    // observation identical on all honest nodes.
    rec.committed       = m_curCommitCert;
    rec.appended        = m_blockchain.size() > m_chainLenAtStart;
    rec.conflicts       = m_curConflicts;

    NS_LOG_INFO("CloseRound node=" << m_nodeId << " r=" << rec.round
                << " primary=" << rec.primary << " I=" << rec.invalidProposal
                << " M=" << rec.missedProposal << " committed=" << rec.committed
                << " appended=" << rec.appended
                << " conflicts=" << rec.conflicts.size());

    // Sliding window: keep only the last W rounds.
    m_history.push_back(rec);
    while (m_history.size() > m_eligW)
        m_history.pop_front();

    // Equation 3.27: flag v in round r if F(v) > theta.
    // theta = 0.5 with w1 = 1: an invalid Falcon signature cannot come from an
    // honest node (an honest signer always produces a verifying signature), so
    // a single invalid proposal (F = 1 > 0.5) is sufficient evidence to flag.
    // Only the most recent flag round is stored, because a flag in [r-K, r-1]
    // exists iff the latest one is >= r-K.
    uint32_t totalNodes = m_peers.size() + 1;
    for (uint32_t v = 0; v < totalNodes; ++v)
        if (FaultScore(v) > m_eligTheta)
            m_lastFlagged[v] = rec.round;

    // Per-round CSV and summary: highest-id node only (honest by construction,
    // since the Byzantine set is 0..f-1), mirroring SampleMetrics().
    if (m_nodeId == totalNodes - 1)
    {
        m_roundsClosed++;
        // "Committed" in the log and summary = the logging node's chain grew,
        // the same notion as counting heights in the per-block CSV.
        if (rec.appended)
        {
            m_roundsCommitted++;
            m_sumFinality += m_curFinality;
            m_sumTps      += m_curTps;
        }

        if (!m_roundLogFile.empty())
        {
            bool fresh;
            {
                std::ifstream probe(m_roundLogFile);
                fresh = !probe.good() || probe.peek() == std::ifstream::traits_type::eof();
            }
            std::ofstream f(m_roundLogFile, std::ios_base::app);
            if (fresh)
                f << "round,primary,E_size,excluded,committed,finality_ms,tps,"
                     "invalid_proposal,commit_cert,missed_proposal,"
                     "conflicting_voters\n";

            std::stringstream ex;
            bool first = true;
            for (uint32_t v : m_excluded)
            {
                ex << (first ? "" : ";") << v;
                first = false;
            }
            f << rec.round << ","
              << rec.primary << ","
              << (totalNodes - m_excluded.size()) << ","
              << ex.str() << ","
              << (rec.appended ? 1 : 0) << ","
              << (rec.appended ? m_curFinality * 1000.0 : 0.0) << ","
              << (rec.appended ? m_curTps : 0.0) << ","
              // Diagnostics (cause of a lost round): invalid proposal seen,
              // and whether a Commit quorum was seen even if not appended.
              << (rec.invalidProposal ? 1 : 0) << ","
              << (rec.committed ? 1 : 0) << ","
              << (rec.missedProposal ? 1 : 0) << ","
              << rec.conflicts.size() << "\n";
        }
    }
}

// Equation 3.26: F(v) = w1*I(v) + w2*C(v) + w3*M(v), counted over the window.
// I and M are charged to the round's scheduled primary; C to the voter.
double QChainNode::FaultScore(uint32_t v) const
{
    uint32_t I = 0, C = 0, M = 0;
    for (const auto& rec : m_history)
    {
        if (rec.primary == v && rec.invalidProposal) I++;
        if (rec.primary == v && rec.missedProposal)  M++;
        auto it = rec.conflicts.find(v);
        if (it != rec.conflicts.end()) C += it->second;
    }
    return m_eligW1 * I + m_eligW2 * C + m_eligW3 * M;
}

// Equation 3.29: L(v) = successful proposals / proposals as primary in the
// window; L(v) = 1 if v has not been primary in the window.
double QChainNode::SuccessRatio(uint32_t v) const
{
    uint32_t asPrimary = 0, ok = 0;
    for (const auto& rec : m_history)
    {
        if (rec.primary != v) continue;
        asPrimary++;
        if (rec.committed) ok++;
    }
    return asPrimary == 0 ? 1.0 : static_cast<double>(ok) / asPrimary;
}

void QChainNode::ComputeEligibleSet(uint64_t r)
{
    m_excluded.clear();
    if (!m_eligibility)
        return;                         // E(r) = N: Equation 3.9 path

    uint32_t totalNodes = m_peers.size() + 1;

    // Equation 3.24b: eps_v(r) = 0 if v was flagged in [r-K, r-1] or
    // L(v) < Lmin. These are the candidates for exclusion.
    struct Cand { uint32_t id; double F; };
    std::vector<Cand> cand;
    for (uint32_t v = 0; v < totalNodes; ++v)
    {
        auto it = m_lastFlagged.find(v);
        bool flagged = (it != m_lastFlagged.end()) && (it->second + m_eligK >= r);
        bool lowL    = SuccessRatio(v) < m_eligLmin;
        if (flagged || lowL)
            cand.push_back({v, FaultScore(v)});
    }

    // Equation 3.28 (revised): |N| - |E(r)| <= f, with f = floor((|N|-1)/3).
    // At most f nodes are excluded, so E(r) always keeps at least one honest
    // node whenever at most f are Byzantine. The former extra condition
    // |E(r)| >= 3f+1 was dropped: with f = floor((|N|-1)/3) it left room for
    // only (|N|-1) mod 3 exclusions (one at |N| = 20). It is not needed for
    // safety, because the quorum is still floor(2|N|/3)+1 over ALL of N
    // (Eq 3.14): E(r) only decides who may propose, never who votes.
    uint32_t f       = (totalNodes - 1) / 3;
    uint32_t maxExcl = f;

    // If more candidates than the cap: highest F first, ties -> lower id.
    std::sort(cand.begin(), cand.end(), [](const Cand& a, const Cand& b) {
        if (a.F != b.F) return a.F > b.F;
        return a.id < b.id;
    });
    for (uint32_t i = 0; i < cand.size() && i < maxExcl; ++i)
        m_excluded.insert(cand[i].id);
}

void QChainNode::CheckEligibleSetAgreement(uint64_t r)
{
    uint32_t totalNodes = m_peers.size() + 1;
    std::stringstream s;
    for (uint32_t v = 0; v < totalNodes; ++v)
        if (m_excluded.count(v) == 0)
            s << v << ",";
    std::string h = Sha256Hex16(s.str());

    if (!m_hashLogFile.empty())
    {
        std::ofstream f(m_hashLogFile, std::ios_base::app);
        f << r << "," << m_nodeId << "," << (m_isMalicious ? 1 : 0) << ","
          << (totalNodes - m_excluded.size()) << "," << h << "\n";
    }

    // Requirement 8: all honest nodes must hold the same E(r). Byzantine
    // nodes run the same code here but are not trusted, so not asserted.
    if (!m_isMalicious)
    {
        auto it = g_honestEHash.find(r);
        if (it == g_honestEHash.end())
            g_honestEHash[r] = h;
        else
            NS_ABORT_MSG_IF(it->second != h,
                            "E(r) disagreement at round " << r << ": node "
                            << m_nodeId << " has " << h << ", expected "
                            << it->second);
        g_eHashChecks++;
    }
}

// Vote payload "digest|senderId|view". The sender id makes a vote
// attributable, which is what allows conflicting votes C(v) to be counted.
std::string QChainNode::VotePayload(const std::string& digest) const
{
    return digest + "|" + std::to_string(m_nodeId) + "|" + std::to_string(m_viewNumber);
}

bool QChainNode::ParseVote(const std::string& payload, std::string& digest,
                           uint32_t& sender, uint64_t& view)
{
    size_t a = payload.find('|');
    if (a == std::string::npos) return false;
    size_t b = payload.find('|', a + 1);
    if (b == std::string::npos) return false;
    digest = payload.substr(0, a);
    sender = std::stoul(payload.substr(a + 1, b - a - 1));
    view   = std::stoull(payload.substr(b + 1));
    return true;
}

// C(v): a node that, in the same round and the same phase, votes for two
// different digests has equivocated. Counted at most once per node per round.
void QChainNode::RecordVote(uint32_t phase, uint32_t sender, uint64_t view,
                            const std::string& digest)
{
    if (view != m_viewNumber) return;   // only votes of the current round
    auto key = std::make_pair(phase, sender);
    auto it  = m_curVoteDigest.find(key);
    if (it == m_curVoteDigest.end())
        m_curVoteDigest[key] = digest;
    else if (it->second != digest)
        m_curConflicts[sender] = 1;

    // Vote certificates over DISTINCT senders. Honest nodes vote only after
    // verifying the proposal, so:
    //  - f+1 Prepare votes for one digest contain at least one honest vote,
    //    which proves a valid proposal existed, even to a node that never
    //    received the Pre-Prepare itself (f+1 suffices: we establish a fact,
    //    we do not decide anything with it);
    //  - a Commit quorum (Eq 3.14, unchanged) proves the round succeeded.
    uint32_t total    = m_peers.size() + 1;
    uint32_t required = ((2 * total) / 3) + 1;
    uint32_t fPlus1   = (total - 1) / 3 + 1;
    if (phase == MSG_PREPARE)
    {
        auto& s = m_curPrepSenders[digest];
        s.insert(sender);
        if (s.size() >= fPlus1 &&
            Simulator::Now().GetSeconds() <=
                m_roundStart + m_eligAlpha * m_roundInterval.GetSeconds())
            m_curValidOnTime = true;    // valid proposal by T_deadline (Eq 3.25)
    }
    else if (phase == MSG_COMMIT)
    {
        auto& s = m_curCommitSenders[digest];
        s.insert(sender);
        if (s.size() >= required)
            m_curCommitCert = true;
    }
}

std::vector<std::string> QChainNode::GetChainHashes() const
{
    std::vector<std::string> h;
    for (const auto& b : m_blockchain)
        h.push_back(b.hash);
    return h;
}

uint64_t QChainNode::GetPrevHashRejects() const { return m_prevHashRejects; }
uint64_t QChainNode::GetOutOfTurnRejects() const { return m_outOfTurnRejects; }
bool     QChainNode::IsMalicious() const        { return m_isMalicious; }

void QChainNode::FinishRun()
{
    if (m_roundOpen)
        CloseRound();
    m_stats.fragmentsIncomplete += m_fragBufs.size();

    if (m_nodeId != m_peers.size())     // logging node = highest id
        return;

    uint64_t lost = m_roundsClosed - m_roundsCommitted;
    double meanFin = m_roundsCommitted ? m_sumFinality / m_roundsCommitted : 0.0;
    double meanTps = m_roundsCommitted ? m_sumTps / m_roundsCommitted : 0.0;
    NS_LOG_UNCOND("ELIG_SUMMARY eligibility=" << (m_eligibility ? 1 : 0)
                  << " rounds=" << m_roundsClosed
                  << " committed=" << m_roundsCommitted
                  << " lost=" << lost
                  << " mean_finality_ms=" << meanFin * 1000.0
                  << " mean_tps=" << meanTps
                  << " honest_hash_checks=" << g_eHashChecks);
}

/* =========================================================
 * CONSENSUS ROUND
 *
 * Flow per round:
 *   1. SelectPrimary() — determine role for this view
 *   2. If PRIMARY: OrderTransactions() then PrePreparePhase()
 *   3. If REPLICA:  flush pool so txs don't age beyond roundInterval
 *   4. Schedule next round
 *
 * Note: replicas do NOT call OrderTransactions(). Their pool is
 * flushed instead. This ensures:
 *   - No stale tx accumulation on replicas
 *   - kafkaLatency is bounded to max one roundInterval (0.5s)
 *   - When a replica becomes primary next round, it starts with a
 *     fresh pool enriched by gossip from the last 0.5s only
 * ========================================================= */
void QChainNode::StartConsensusRound()
{
    // Round r-1 is finished (tau = 3 s >> ~10 ms finality), so record what
    // this node observed in it before moving to round r.
    if (m_roundOpen)
        CloseRound();

    // Discard partially received fragmented messages older than two rounds
    // (a lost fragment; there is no retransmission).
    for (auto it = m_fragBufs.begin(); it != m_fragBufs.end();)
    {
        if (it->second.firstSeen < Simulator::Now().GetSeconds()
                                    - 2.0 * m_roundInterval.GetSeconds())
        {
            m_stats.fragmentsIncomplete++;
            it = m_fragBufs.erase(it);
        }
        else
            ++it;
    }

    m_viewNumber++;                       // Eq 3.8: r advances every round
    ComputeEligibleSet(m_viewNumber);     // E(r) from rounds <= r-1 only
    SelectPrimary();                      // Eq 3.9 or Eq 3.24
    OpenRound();                          // t_start(r), reset observations
    CheckEligibleSetAgreement(m_viewNumber);

    if (m_nodeType == NODE_PRIMARY)
    {
        OrderTransactions();

        uint32_t batchSize = m_transactionsPerRound;
        double perTxSign   = m_useFalcon ? kFalconSignMs : kEcdsaSignMs;
        m_cryptoSignDelay  = batchSize * perTxSign;

        Simulator::Schedule(Seconds(m_cryptoSignDelay),
                            &QChainNode::PrePreparePhaseDelayed,
                            this);
    }
    else
    {
        // Replica: flush pool every round to prevent tx ageing.
        // Replicas validate blocks from the PrePrepare message (network),
        // not from their local pool — so flushing is safe for consensus.
        if (m_clearMempool)
        {
            std::queue<Transaction> empty;
            std::swap(m_transactionPool, empty);
        }
    }

    m_roundEvent = Simulator::Schedule(m_roundInterval,
                       &QChainNode::StartConsensusRound,
                       this);
}

/* =========================================================
 * PRE-PREPARE
 * Primary builds the block from m_orderedTransactions and broadcasts.
 * block.timestamp is set here — this is t₃ (proposal time).
 * kafkaLatency per tx = block.timestamp - tx.timestamp = t₃ - t₁.
 * ========================================================= */
void QChainNode::PrePreparePhaseDelayed()
{
    // Called after crypto signing delay elapses.
    // m_cryptoSignDelay has already been added to sim-time by the Schedule() call,
    // so Simulator::Now() inside PrePreparePhase correctly captures the post-signing t₃.
    NS_LOG_INFO("Node " << m_nodeId << " crypto signing done ("
                << (m_useFalcon ? "Falcon-512" : "ECDSA")
                << " delay=" << m_cryptoSignDelay * 1000.0 << "ms)");
    PrePreparePhase();
}

 void QChainNode::PrePreparePhase()
{
    if (m_orderedTransactions.empty())
        return;

    Block block;
    block.height    = m_blockchain.size() + 1;
    block.timestamp = Simulator::Now().GetSeconds(); // t₃: proposal time
    block.creatorId = m_nodeId;
    block.previousHash = m_blockchain.empty()
                         ? "GENESIS"
                         : m_blockchain.back().hash;

    // Pull exactly txCount txs from the ordered queue into the block
    while (!m_orderedTransactions.empty() &&
           block.transactions.size() < m_transactionsPerRound)
    {
        block.transactions.push_back(m_orderedTransactions.front());
        m_orderedTransactions.pop_front();
    }

    // block.hash = block.CalculateHash();

    // block.signature = GenerateFalconSignature(block.hash);

    block.hash = block.CalculateHash();

    // TEMPORARY: verify Kafka total ordering (Equation 2.14) holds within the block
    // for (size_t i = 1; i < block.transactions.size(); ++i)
    //     NS_ASSERT_MSG(block.transactions[i-1].offset < block.transactions[i].offset,
    //                   "Kafka offset ordering violated (Eq 2.14)");

    // Byzantine primary behaviour (Section 2.3.1.1(ii)): with probability
    // kMaliciousActionProb the node signs a digest other than the block's own,
    // so honest replicas reject the proposal at VerifyFalconSignature() and no
    // quorum forms. This exercises the fault model of Equation 2.7 rather than
    // asserting it.
    //
    // ByzantineMode selects the attack (default "tamper" = the original
    // behaviour, with the random draw in the same place, so default runs are
    // unchanged):
    //   tamper     - sign a wrong digest              -> I(v) at replicas
    //   withhold   - send no Pre-Prepare at all       -> M(v) at replicas
    //   equivocate - propose honestly; misbehave as a voter (PreparePhase)
    if (m_isMalicious && m_byzMode == "withhold" &&
        m_rand->GetValue(0.0, 1.0) < kMaliciousActionProb)
    {
        // Withholding primary: the block is built but never broadcast and the
        // primary casts no vote. Nobody (including the primary itself) sees a
        // valid proposal by T_deadline, so every node records M(v).
        m_stats.maliciousActions++;
        NS_LOG_WARN("Byzantine primary " << m_nodeId
                    << " withholding block " << block.height);
        return;
    }

    if (m_isMalicious && m_byzMode == "tamper" &&
        m_rand->GetValue(0.0, 1.0) < kMaliciousActionProb)
    {
        block.signature = GenerateFalconSignature(block.hash + "_TAMPERED");
        m_stats.maliciousActions++;
        NS_LOG_WARN("Byzantine primary " << m_nodeId
                    << " proposing block " << block.height
                    << " with invalid signature");
    }
    else
    {
        block.signature = GenerateFalconSignature(block.hash);
    }

    // Eligibility bookkeeping: the primary does not receive its own
    // Pre-Prepare, so it records the outcome a replica would see by running
    // the same verification. VerifyFalconSignature has no side effects.
    if (VerifyFalconSignature(block.hash, block.signature))
    {
        if (Simulator::Now().GetSeconds() <=
            m_roundStart + m_eligAlpha * m_roundInterval.GetSeconds())
            m_curValidOnTime = true;
    }
    else
    {
        m_curInvalid = true;
    }

    // Stamp proposal time for finality measurement (t₃)
    if (m_blockProposalTime.find(block.hash) == m_blockProposalTime.end())
        m_blockProposalTime[block.hash] = Simulator::Now().GetSeconds();
    g_proposalTime[block.hash] = Simulator::Now().GetSeconds();

    m_pendingBlocks[block.hash] = block;

    // Broadcast full block to all peers — replicas validate from this message
    {
        std::string wire = block.Serialize();
        size_t perCopy = (m_fragmentation && wire.size() + kSeqTsHeader > kUdpMaxPayload)
                         ? (wire.size() + kFragChunk - 1) / kFragChunk : 1;
        m_stats.ppBroadcasts++;
        m_stats.ppFragmentsPerCopy += perCopy;
        m_stats.ppBytesPerCopy     += wire.size();
        Broadcast(MSG_PRE_PREPARE, wire);
    }

    m_stats.blocksCreated++;
    NS_LOG_INFO("Primary " << m_nodeId << " proposed block " << block.height
                << " with " << block.transactions.size() << " txs");

    // Primary casts its own implicit Prepare vote
    PreparePhase(block);
}

/* =========================================================
 * PREPARE PHASE
 * ========================================================= */
void QChainNode::PreparePhase(const Block& block)
{
    if (localHasPrepared[m_nodeId].count(block.hash) > 0)
        return;
    localHasPrepared[m_nodeId].insert(block.hash);

    m_prepareVotes[block.hash]++;
    NS_LOG_INFO("Node " << m_nodeId << " prepare votes for block "
                << block.height << " = " << m_prepareVotes[block.hash]
                << " / " << (((2 * (m_peers.size() + 1)) / 3) + 1));
    
    RecordVote(MSG_PREPARE, m_nodeId, m_viewNumber, block.hash);
    Broadcast(MSG_PREPARE, VotePayload(block.hash));

    // Equivocating voter (ByzantineMode = "equivocate"): with probability
    // kMaliciousActionProb, also broadcast a Prepare for a second, different
    // digest in the same round. Every honest receiver then holds two
    // Prepares from this sender for different digests -> C(v). The fake
    // digest is the same for all equivocators, so at most f = 6 senders back
    // it: below the f+1 needed to count as evidence of a valid proposal, and
    // far below the quorum, so it cannot affect consensus.
    if (m_isMalicious && m_byzMode == "equivocate" &&
        m_rand->GetValue(0.0, 1.0) < kMaliciousActionProb)
    {
        std::string fake = block.hash + "_EQUIVOCATE";
        m_stats.maliciousActions++;
        NS_LOG_WARN("Byzantine voter " << m_nodeId
                    << " equivocating on block " << block.height);
        // The equivocator follows the protocol in every other respect, and it
        // knows it sent this vote, so it records it exactly as every receiver
        // does. Otherwise it would never see its own conflict, would compute
        // a different E(r) (excluding the other equivocators but not itself),
        // believe it is primary and flood the bus with out-of-turn proposals:
        // a different, bandwidth attack that this mode is not meant to model.
        RecordVote(MSG_PREPARE, m_nodeId, m_viewNumber, fake);
        Broadcast(MSG_PREPARE, VotePayload(fake));
    }

    uint32_t total    = m_peers.size() + 1;
    uint32_t required = ((2 * total) / 3) + 1;
    if (m_prepareVotes[block.hash] >= required)
        CommitPhase(block);
}

/* =========================================================
 * COMMIT PHASE
 * ========================================================= */
void QChainNode::CommitPhase(const Block& block)
{
    if (localHasCommitted[m_nodeId].count(block.hash) > 0)
        return;
    localHasCommitted[m_nodeId].insert(block.hash);

    m_commitVotes[block.hash]++;
    RecordVote(MSG_COMMIT, m_nodeId, m_viewNumber, block.hash);
    Broadcast(MSG_COMMIT, VotePayload(block.hash));

    uint32_t total    = m_peers.size() + 1;
    uint32_t required = ((2 * total) / 3) + 1;
    if (m_commitVotes[block.hash] >= required)
        FinalizeBlock(block);
}

/* =========================================================
 * FINALIZE BLOCK + METRICS
 *
 * Latency model:
 *
 *   t₁ = tx.timestamp          set in GenerateTransaction() or Kafka pad
 *                               = user submission / Kafka delivery time
 *
 *   t₃ = block.timestamp       set in PrePreparePhase()
 *                               = block proposal time
 *
 *   t₄ = Simulator::Now()      at FinalizeBlock()
 *                               = block confirmed on chain
 *
 *   kafkaLatency = t₃ - t₁    = time from user submission → block proposal
 *                               = Kafka ordering queue wait
 *                               bounded by roundInterval (0.5s) due to
 *                               replica pool flush each round
 *
 *   finalityTime = t₄ - t₃    = PBFT consensus duration (proposal → confirmed)
 *                               = ~10ms on CSMA 100Mbps with 20 nodes
 *
 *   totalLatency = kafkaLatency + finalityTime
 *                = (t₃ - t₁) + (t₄ - t₃)
 *                = t₄ - t₁
 *                = full user-perceived end-to-end latency
 *
 * Expected values with gossip + roundInterval=0.5s:
 *   kafkaLatency  ≈ 0–0.5s   (bounded by replica pool flush)
 *   finalityTime  ≈ 0.010s   (PBFT on CSMA ~7µs delay × 3 phases × 20 nodes)
 *   totalLatency  ≈ 0.01–0.5s mean ~0.25s
 * ========================================================= */
void QChainNode::FinalizeBlock(const Block& block)
{
    // Duplicate finalization guard
    if (std::find_if(m_blockchain.begin(), m_blockchain.end(),
                     [&](const Block& b){ return b.hash == block.hash; })
        != m_blockchain.end())
        return;
    
    // Reject a block whose height is already occupied by a different block.
    // Enforces the one-block-per-height property of Theorem 1 (safety).
    if (!m_blockchain.empty() && block.height <= m_blockchain.back().height)
    {
        NS_LOG_WARN("Node " << m_nodeId << " rejected block at height "
                    << block.height << " — height already committed");
        return;
    }

    // Chain linkage backstop (Section 3.4.2.4): never append a block that
    // does not link to the local tip, even if a commit quorum was observed.
    {
        const std::string tip = m_blockchain.empty()
                                ? "GENESIS" : m_blockchain.back().hash;
        if (block.previousHash != tip)
        {
            m_prevHashRejects++;
            NS_LOG_WARN("Node " << m_nodeId << " did not append block "
                        << block.height << " - previousHash mismatch");
            return;
        }
    }

    uint32_t totalNodes = m_peers.size() + 1;
    uint32_t required   = ((2 * totalNodes) / 3) + 1;
    if (m_commitVotes[block.hash] < required)
        return;

    Block finalBlock = block;
    finalBlock.finalized = true;
    m_blockchain.push_back(finalBlock);

    std::string blockHash = block.hash;
    m_pendingBlocks.erase(blockHash);

    m_stats.blocksFinalized++;
    m_stats.transactionsCommitted += finalBlock.transactions.size();

    m_txCommittedWindow += finalBlock.transactions.size();

    // --- METRIC: Finality (t₄ - t₃) ---
    double finalityTime = 0.0;
    if (m_blockProposalTime.find(blockHash) != m_blockProposalTime.end())
        finalityTime = Simulator::Now().GetSeconds() - m_blockProposalTime[blockHash];

    // --- METRIC: Kafka Latency + Total Latency ---
    double kafkaLatency = 0.0;
    if (!finalBlock.transactions.empty())
    {
        double sum = 0.0;
        for (const auto& tx : finalBlock.transactions)
            sum += (finalBlock.timestamp - tx.timestamp); // t₃ - t₁ per tx
        kafkaLatency = sum / finalBlock.transactions.size();
    }

    // Total user-perceived latency = Kafka queue wait + PBFT consensus
    double totalLatency = kafkaLatency + finalityTime; // t₄ - t₁

    // --- METRIC: Block size and compression ---
    // double rawSize          = finalBlock.Serialize().size();
    // double transactionCount = finalBlock.transactions.size();

    // Zstd compression curve: improves with data volume, stabilises ~65% at 80k+ txs
    std::string serialized = finalBlock.Serialize();
    std::string compressed;

    double compressionRatio = CompressBlock(serialized, compressed);  // Eq 3.34
    double rawSize          = static_cast<double>(serialized.size()); // S_u
    double compressedSize   = static_cast<double>(compressed.size()); // S_c
    double storageSaving    = (1.0 - compressionRatio) * 100.0;       // Eq 3.53
    double transactionCount = finalBlock.transactions.size();

    // --- METRIC: Energy per block ---
    // E = (5µWh × tx_count) + (1µWh × peer_count broadcast overhead)
    double blockEnergy = (0.000005 * transactionCount) + (m_peers.size() * 0.000001);

    // --- METRIC: TPS ---
    // Anchored to finalityTime (actual settlement throughput)
    // double tps = transactionCount / std::max(finalityTime, 0.001);
    // TPS denominator: PBFT finality time + primary signing overhead.
    // This correctly reflects the throughput bound including crypto cost.
    // For Falcon: signing 100 txs = 20 ms added to the effective round time.
    // The verification delay at replicas is already embedded in finalityTime
    // because PreparePhase is now scheduled after the verify delay elapses,
    // which stretches t₄ - t₃.
    //
    // Signing overhead = the PRIMARY's signing delay for this block
    // (transactions x per-tx sign time), identical on every node. It used to
    // be this node's own m_cryptoSignDelay, which is only set when the node is
    // itself primary: a replica that had not yet been primary used 0, and
    // every analysis averages all 20 nodes' rows, so early rows overstated TPS.
    double perTxSign      = m_useFalcon ? kFalconSignMs : kEcdsaSignMs;
    double cryptoOverhead = transactionCount * perTxSign;
    double effectiveTime  = std::max(finalityTime + cryptoOverhead, 0.001);
    double tps            = transactionCount / effectiveTime;

    // Per-round log values (same TPS definition as the per-block CSV).
    m_curFinality = finalityTime;
    m_curTps      = tps;

    // Proposal-anchored metrics (Section 3.6.2: "from when a block is first
    // proposed until it is committed"). finalityTime above starts at THIS
    // node's receipt of the Pre-Prepare; finalityProp starts at the primary's
    // proposal t3, so it includes the Pre-Prepare's time on the wire. For the
    // primary's own row the two are equal.
    double t3Prop = g_proposalTime.count(blockHash) ? g_proposalTime[blockHash]
                                                    : finalBlock.timestamp;
    double finalityProp = Simulator::Now().GetSeconds() - t3Prop;
    double tpsProp      = transactionCount
                          / std::max(finalityProp + cryptoOverhead, 0.001);
    double latencyProp  = kafkaLatency + finalityProp;   // t4 - t1 exactly

    NS_LOG_UNCOND("FINALIZE node=" << m_nodeId << " block=" << finalBlock.height
              << " txs=" << finalBlock.transactions.size()
              << " file=" << m_outputFile);

    // --- CSV OUTPUT ---
    // Columns: time, tx_count, raw_size, tps, latency, finality, compression, energy, nodes
    // std::ofstream outFile(m_outputFile, std::ios_base::app);
    // outFile << Simulator::Now().GetSeconds() << ","
    //         << transactionCount              << ","
    //         << rawSize                       << ","
    //         << tps                           << ","
    //         << totalLatency                  << ","  // full user latency (kafkaLatency + finality)
    //         << finalityTime                  << ","  // PBFT settlement time only
    //         << (compressionRatio * 100.0)    << ","
    //         << blockEnergy                   << ","
    //         << m_totalNodes                  << "\n";
    // outFile.close();
    // Columns: time, tx_count, raw_size, compressed_size, compression_ratio,
    //  storage_saving_pct, tps, latency, finality, energy, nodes
    std::ofstream outFile(m_outputFile, std::ios_base::app);
    outFile << Simulator::Now().GetSeconds() << ","
            << transactionCount              << ","
            << finalBlock.height             << ","
            << rawSize                       << ","   // S_u
            << compressedSize                << ","   // S_c
            << compressionRatio              << ","   // CR (Eq 3.34)
            << storageSaving                 << ","   // SS % (Eq 3.53)
            << tps                           << ","
            << totalLatency                  << ","
            << finalityTime                  << ","
            << blockEnergy                   << ","
            << m_totalNodes;
    if (m_propCols)   // --propCols: 3 extra columns; default CSV unchanged
        outFile << "," << finalityProp << "," << tpsProp << "," << latencyProp;
    outFile << "\n";
    outFile.close();

    NS_LOG_INFO("Block " << finalBlock.height << " finalized | txs="
                << finalBlock.transactions.size()
                << " latency=" << totalLatency << "s"
                << " finality=" << finalityTime << "s"
                << " tps=" << tps);
}

/* =========================================================
 * NETWORK — SEND / BROADCAST / RECEIVE
 * ========================================================= */
void QChainNode::SendTo(uint32_t peerId, MessageType type,
                        const std::string& payload)
{
    auto it = m_peers.find(peerId);
    if (it == m_peers.end()) return;

    // Fits in one UDP datagram (or fragmentation disabled): unchanged path.
    if (!m_fragmentation || payload.size() + kSeqTsHeader <= kUdpMaxPayload)
    {
        SendDatagram(it->second, type, payload);
        return;
    }

    // APPLICATION-LEVEL FRAGMENTATION. A message larger than the UDP limit
    // (a Falcon Pre-Prepare above ~45 tx) is split into numbered pieces:
    //   MSG_FRAGMENT payload = "msgId|index|count|origType|" + chunk
    // The receiver buffers pieces per (sender address, msgId) and processes
    // the message only when all `count` pieces have arrived. There is no
    // retransmission: if any piece is lost the whole message is lost, the
    // same outcome as losing one IP fragment of an unfragmented datagram.
    //
    // Pacing: the pieces leave no faster than PacingRate, as a blocking
    // socket would release them. Without it the whole burst (e.g. 19 peers
    // x 6 pieces x 45 IP fragments) is queued in one instant and the
    // 1000-packet interface queue drops most of it. The default, 80 Mbit/s,
    // is 80% of the 100 Mbit/s link: pacing at the full line rate still
    // lost fragments on the shared CSMA bus (contention with votes and
    // gossip), while 80 and 50 Mbit/s lost none (500-tx Falcon, seed 1).
    // Small messages (votes, gossip) are not paced, so the path above is
    // untouched.
    uint64_t msgId = m_fragMsgSeq++;
    uint32_t count = (payload.size() + kFragChunk - 1) / kFragChunk;
    m_stats.fragmentedMessages++;
    Ipv4Address to = it->second;
    for (uint32_t i = 0; i < count; ++i)
    {
        std::ostringstream h;
        h << msgId << "|" << i << "|" << count << "|" << (uint32_t)type << "|";
        std::string frag = h.str() + payload.substr(i * kFragChunk, kFragChunk);

        // Bytes on the wire: payload + SeqTs + UDP/IP + per-IP-fragment
        // IP (20) and Ethernet (18) headers at the 1500-byte MTU.
        double wireBytes = frag.size() + kSeqTsHeader + 8
                           + std::ceil((frag.size() + kSeqTsHeader + 8) / 1480.0) * 38.0;
        Time start = std::max(Simulator::Now(), m_nextFragSend);
        m_nextFragSend = start + Seconds(wireBytes * 8.0 / m_pacingBps);
        m_stats.fragmentsSent++;
        if (start == Simulator::Now())
            SendDatagram(to, MSG_FRAGMENT, frag);
        else
            Simulator::Schedule(start - Simulator::Now(),
                                [this, to, frag]() { SendDatagram(to, MSG_FRAGMENT, frag); });
    }
}

bool QChainNode::SendDatagram(Ipv4Address to, MessageType type,
                              const std::string& payload)
{
    Ptr<Packet> packet = Create<Packet>((uint8_t*)payload.c_str(), payload.size());
    SeqTsHeader header;
    header.SetSeq((uint32_t)type);
    packet->AddHeader(header);

    int sent = m_socket->SendTo(packet, 0, InetSocketAddress(to, m_port));
    if (sent < 0)
    {
        NS_LOG_WARN("Node " << m_nodeId << " SendTo " << to
                    << " FAILED (type=" << type << ", size=" << payload.size() << ")");
        return false;
    }
    m_stats.messagesSent++;
    m_stats.bytesSent += payload.size() + kSeqTsHeader;
    return true;
}

bool QChainNode::Reassemble(uint32_t fromIp, const std::string& frag,
                            MessageType& type, std::string& whole)
{
    // Parse "msgId|index|count|origType|" then the chunk.
    size_t p[4];
    size_t pos = 0;
    for (int k = 0; k < 4; ++k)
    {
        p[k] = frag.find('|', pos);
        if (p[k] == std::string::npos) return false;
        pos = p[k] + 1;
    }
    uint64_t msgId = std::stoull(frag.substr(0, p[0]));
    uint32_t idx   = std::stoul(frag.substr(p[0] + 1, p[1] - p[0] - 1));
    uint32_t cnt   = std::stoul(frag.substr(p[1] + 1, p[2] - p[1] - 1));
    uint32_t ty    = std::stoul(frag.substr(p[2] + 1, p[3] - p[2] - 1));
    if (cnt == 0 || idx >= cnt) return false;

    auto key = std::make_pair(fromIp, msgId);
    auto it = m_fragBufs.find(key);
    if (it == m_fragBufs.end())
    {
        FragBuf b;
        b.type = (MessageType)ty;
        b.count = cnt;
        b.have = 0;
        b.firstSeen = Simulator::Now().GetSeconds();
        b.parts.assign(cnt, std::string());
        it = m_fragBufs.emplace(key, std::move(b)).first;
    }
    FragBuf& b = it->second;
    if (!b.parts[idx].empty()) return false;          // duplicate
    b.parts[idx] = frag.substr(pos);
    if (++b.have < b.count) return false;

    whole.clear();
    for (auto& part : b.parts) whole += part;
    type = b.type;
    m_fragBufs.erase(it);
    m_stats.messagesReassembled++;
    return true;
}

void QChainNode::Broadcast(MessageType type, const std::string& payload)
{
    for (auto& p : m_peers)
        SendTo(p.first, type, payload);
}

void QChainNode::HandleRead(Ptr<Socket> socket)
{
    Ptr<Packet> packet;
    Address from;
    while ((packet = socket->RecvFrom(from)))
    {
        m_stats.messagesReceived++;

        SeqTsHeader header;
        packet->RemoveHeader(header);

        uint32_t size = packet->GetSize();
        std::vector<uint8_t> buffer(size);
        packet->CopyData(buffer.data(), size);

        std::string payload(buffer.begin(), buffer.end());
        MessageType type = (MessageType)header.GetSeq();
        if (type == MSG_FRAGMENT)
        {
            std::string whole;
            uint32_t ip = InetSocketAddress::ConvertFrom(from).GetIpv4().Get();
            if (Reassemble(ip, payload, type, whole))
                ProcessMessage(0, type, whole);
            continue;
        }
        ProcessMessage(0, type, payload);
    }
}

/* =========================================================
 * MESSAGE HANDLER
 * ========================================================= */
void QChainNode::ProcessMessage(uint32_t senderId, MessageType type,
                                const std::string& payload)
{
    uint32_t total    = m_peers.size() + 1;
    uint32_t required = ((2 * total) / 3) + 1;

    switch (type)
    {
        case MSG_PRE_PREPARE:
        {
            Block block = Block::Deserialize(payload);

            uint32_t txsInBlock  = block.transactions.size();
            double   perTxVerify = m_useFalcon ? kFalconVerifyMs : kEcdsaVerifyMs;
            double   verifyDelay = txsInBlock * perTxVerify;

            // FullSignatures: charge exactly the signatures present - every
            // transaction signature plus the block signature (verified below).
            uint32_t sigsPresent = 1;
            if (m_fullSigs)
            {
                for (const auto& tx : block.transactions)
                    if (!tx.signature.empty() && tx.signature != "KAFKA_PRE_VALIDATED")
                        sigsPresent++;
                verifyDelay = sigsPresent * perTxVerify;
            }

            // Proposer check (PBFT): only the scheduled primary of the current
            // round may propose. Without this, a node that computes a
            // different E(r) (allowed for a Byzantine node) can inject a
            // validly signed, correctly linked rival block at the same height,
            // splitting honest votes. Checked before the signature so an
            // out-of-turn message is never charged to the scheduled primary
            // as I(v). (Modelling note: the surrogate signature is not keyed to
            // a node, so creatorId is taken as authenticated by the block hash
            // the signature covers.)
            if (block.creatorId != m_primaryNode)
            {
                m_outOfTurnRejects++;
                NS_LOG_WARN("Node " << m_nodeId << " REJECTED block "
                            << block.height << " from node " << block.creatorId
                            << " - not the scheduled primary (" << m_primaryNode << ")");
                break;
            }

            // Signature verification. Under quantum attack, ECDSA-authenticated
            // proposals fail here and no Prepare vote is cast, so the block never
            // reaches quorum. Falcon-authenticated proposals verify normally.
            if (!VerifyFalconSignature(block.hash, block.signature))
            {
                NS_LOG_WARN("Node " << m_nodeId << " REJECTED block "
                            << block.height << " — signature verification failed");
                // I(v): charged to this round's scheduled primary. No sender
                // id is needed because the schedule says who the primary is.
                m_curInvalid = true;
                break;
            }

            // FullSignatures: verify every transaction signature too. One bad
            // signature makes the proposal invalid (I(v)), like a bad block
            // signature.
            if (m_fullSigs)
            {
                bool allOk = true;
                for (const auto& tx : block.transactions)
                    if (!VerifyFalconSignature(TxSignData(tx), tx.signature))
                    { allOk = false; break; }
                if (!allOk)
                {
                    NS_LOG_WARN("Node " << m_nodeId << " REJECTED block "
                                << block.height << " - a transaction signature failed");
                    m_curInvalid = true;
                    break;
                }
            }

            // Chain linkage (Section 3.4.2.4): only vote for a block that
            // extends this node's own latest block. Without this check a node
            // that had missed a block would vote for, and commit, a different
            // block at an already-used height, silently forking the chain.
            // Not counted as I(v): the signature is valid; if the majority
            // rejects the block it gathers no Prepare votes and appears as M(v).
            {
                const std::string tip = m_blockchain.empty()
                                        ? "GENESIS" : m_blockchain.back().hash;
                if (block.previousHash != tip)
                {
                    m_prevHashRejects++;
                    NS_LOG_WARN("Node " << m_nodeId << " REJECTED block "
                                << block.height << " - previousHash does not "
                                "match local tip");
                    break;
                }
            }

            // Valid Pre-Prepare: on time if it arrived by
            // T_deadline(r) = t_start(r) + alpha * tau   (Eq 3.25).
            if (Simulator::Now().GetSeconds() <=
                m_roundStart + m_eligAlpha * m_roundInterval.GetSeconds())
                m_curValidOnTime = true;

            m_pendingBlocks[block.hash] = block;
            if (m_blockProposalTime.find(block.hash) == m_blockProposalTime.end())
                m_blockProposalTime[block.hash] = Simulator::Now().GetSeconds();

            Simulator::Schedule(Seconds(verifyDelay),
                [this, block, required]() mutable {
                    PreparePhase(block);
                    if (m_prepareVotes[block.hash] >= required)
                        CommitPhase(block);
                });
            break;
        }
        case MSG_PREPARE:
        {
            // Payload "digest|senderId|view"; counting is still per digest
            // with the same quorum as before (Eq 3.14 unchanged).
            std::string digest; uint32_t voter; uint64_t view;
            if (!ParseVote(payload, digest, voter, view)) break;
            RecordVote(MSG_PREPARE, voter, view, digest);

            m_prepareVotes[digest]++;
            if (m_prepareVotes[digest] >= required)
            {
                auto it = m_pendingBlocks.find(digest);
                if (it != m_pendingBlocks.end())
                    CommitPhase(it->second);
            }
            break;
        }

        case MSG_COMMIT:
        {
            std::string digest; uint32_t voter; uint64_t view;
            if (!ParseVote(payload, digest, voter, view)) break;
            RecordVote(MSG_COMMIT, voter, view, digest);

            m_commitVotes[digest]++;
            if (m_commitVotes[digest] >= required)
            {
                auto it = m_pendingBlocks.find(digest);
                if (it != m_pendingBlocks.end())
                    FinalizeBlock(it->second);
            }
            break;
        }

        case MSG_TRANSACTION:
        {
            // Gossip reception: add to local pool if not already present.
            // No re-gossip — single-hop only to prevent broadcast storm.
            Transaction tx = Transaction::Deserialize(payload);
            m_transactionPool.push(tx);
            while (m_transactionPool.size() > m_maxMempoolSize)
                m_transactionPool.pop();
            break;
        }

    default:
        break;
    }
}

/* =========================================================
 * ZSTD BLOCK COMPRESSION  (Equation 3.34)
 * Returns CR = S_c / S_u ; compressed bytes written to `compressed`.
 * ========================================================= */
double QChainNode::CompressBlock(const std::string& serialized,
                                 std::string& compressed)
{
    size_t bound = ZSTD_compressBound(serialized.size());
    std::vector<char> buf(bound);

    size_t csize = ZSTD_compress(buf.data(), bound,
                                 serialized.data(), serialized.size(),
                                 m_zstdLevel);

    if (ZSTD_isError(csize))
    {
        NS_LOG_WARN("Zstd compression failed: " << ZSTD_getErrorName(csize));
        compressed = serialized;
        return 1.0;
    }

    compressed.assign(buf.data(), csize);
    return static_cast<double>(csize) / static_cast<double>(serialized.size());
}

/* =========================================================
 * SERIALIZATION
 * ========================================================= */
// std::string Transaction::Serialize() const
// {
//     std::stringstream ss;
//     ss << txId << "|" << senderId << "|" << timestamp
//        << "|" << payload << "|" << signature;
//     return ss.str();
// }

/* Signature field writer / reader. Legacy (s_binarySig = false): the field
 * is plain text up to the delimiter, exactly as before. Binary: "#<len>:"
 * followed by len raw bytes, which may contain '|' or '\n'. Hex and the
 * Kafka marker never start with '#', so the reader can tell them apart. */
static void WriteSig(std::ostream& os, const std::string& sig)
{
    if (Transaction::s_binarySig)
        os << "#" << sig.size() << ":";
    os << sig;
}

/** Read up to `delim` (or end); move `pos` past the delimiter. */
static std::string ReadField(const std::string& d, size_t& pos, char delim)
{
    size_t e = d.find(delim, pos);
    if (e == std::string::npos) e = d.size();
    std::string out = d.substr(pos, e - pos);
    pos = (e < d.size()) ? e + 1 : d.size();
    return out;
}

static std::string ReadSig(const std::string& d, size_t& pos, char delim)
{
    if (pos < d.size() && d[pos] == '#')
    {
        size_t colon = d.find(':', pos);
        size_t len = std::stoul(d.substr(pos + 1, colon - pos - 1));
        std::string out = d.substr(colon + 1, len);
        pos = colon + 1 + len;
        if (pos < d.size() && d[pos] == delim) pos++;
        return out;
    }
    return ReadField(d, pos, delim);
}

std::string Transaction::Serialize() const
{
    std::stringstream ss;
    ss << txId << "|" << offset << "|" << senderId << "|" << timestamp
       << "|" << payload << "|";
    WriteSig(ss, signature);
    return ss.str();
}

/** Parse one transaction starting at `pos`; the signature ends at '\n'. */
static Transaction ParseTx(const std::string& d, size_t& pos)
{
    Transaction tx;
    tx.txId      = std::stoull(ReadField(d, pos, '|'));
    tx.offset    = std::stoull(ReadField(d, pos, '|'));
    tx.senderId  = std::stoul(ReadField(d, pos, '|'));
    tx.timestamp = std::stod(ReadField(d, pos, '|'));
    tx.payload   = ReadField(d, pos, '|');
    tx.signature = ReadSig(d, pos, '\n');
    return tx;
}

Transaction Transaction::Deserialize(const std::string& data)
{
    size_t pos = 0;
    return ParseTx(data, pos);
}

std::string Block::CalculateHash() const
{
    std::stringstream data;
    data << height << timestamp << creatorId << previousHash;
    for (auto& tx : transactions) data << tx.txId;

    uint8_t hash[SHA256_DIGEST_LENGTH];
    SHA256_CTX ctx;
    SHA256_Init(&ctx);
    std::string input = data.str();
    SHA256_Update(&ctx, input.c_str(), input.size());
    SHA256_Final(hash, &ctx);

    std::stringstream out;
    for (int i = 0; i < SHA256_DIGEST_LENGTH; i++)
        out << std::hex << std::setw(2) << std::setfill('0') << (int)hash[i];
    return out.str();
}

std::string Block::Serialize() const
{
    std::stringstream ss;
    ss << height << "|" << timestamp << "|" << creatorId
       << "|" << previousHash << "|" << hash << "|";
    WriteSig(ss, signature);
    ss << "|" << transactions.size();
    for (const auto& tx : transactions)
        ss << "\n" << tx.Serialize();
    return ss.str();
}

Block Block::Deserialize(const std::string& data)
{
    Block b;
    size_t pos = 0;
    b.height       = std::stoull(ReadField(data, pos, '|'));
    b.timestamp    = std::stod(ReadField(data, pos, '|'));
    b.creatorId    = std::stoul(ReadField(data, pos, '|'));
    b.previousHash = ReadField(data, pos, '|');
    b.hash         = ReadField(data, pos, '|');
    b.signature    = ReadSig(data, pos, '|');
    size_t txCount = std::stoul(ReadField(data, pos, '\n'));
    for (size_t i = 0; i < txCount && pos < data.size(); ++i)
        b.transactions.push_back(ParseTx(data, pos));
    b.finalized = false;
    return b;
}

} // namespace ns3
