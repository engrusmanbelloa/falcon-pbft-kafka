#ifndef QCHAIN_NODE_H
#define QCHAIN_NODE_H

#include "ns3/application.h"
#include "ns3/socket.h"
#include "ns3/ipv4-address.h"
#include "ns3/random-variable-stream.h"
#include "ns3/event-id.h"

#include <vector>
#include <queue>
#include <deque>
#include <map>
#include <set>
#include <string>
#include <random>   // for std::mt19937 used in gossip shuffle

namespace ns3 {

enum MessageType
{
    MSG_TRANSACTION = 0,
    MSG_ORDERED_TRANSACTION,
    MSG_PRE_PREPARE,
    MSG_PREPARE,
    MSG_COMMIT,
    MSG_BLOCK_FINALIZED,
    MSG_FRAGMENT            ///< one numbered piece of a message > UDP limit
};

enum NodeType
{
    NODE_NORMAL = 0,
    NODE_PRIMARY,
    NODE_REPLICA,
    NODE_MALICIOUS
};


struct Transaction
{
    uint64_t txId;
    uint64_t offset; 
    uint32_t senderId;
    double   timestamp;     // t₁: user submission time (set in GenerateTransaction)
    std::string payload;
    std::string signature;

    Transaction() : txId(0), senderId(0), timestamp(0.0) {}

    /**
     * Wire format of signatures (set once per run from the FullSignatures
     * attribute; identical on every node). false = legacy: the signature
     * field is written as-is (hex text). true = binary: "#<len>:" followed
     * by len raw bytes, so a 666-byte Falcon signature costs 666 bytes on
     * the wire instead of 1,332 hex characters.
     */
    static bool s_binarySig;

    std::string Serialize() const;
    static Transaction Deserialize(const std::string& data);
};

struct Block
{
    uint64_t height;
    double   timestamp;     // t₃: block proposal time (set in PrePreparePhase)
    uint32_t creatorId;
    std::string previousHash;
    std::string hash;
    std::string signature;   // Falcon-512 or ECDSA signature over block.hash
    std::vector<Transaction> transactions;
    bool finalized;

    Block() : height(0), timestamp(0.0), creatorId(0), finalized(false) {}

    std::string CalculateHash() const;
    std::string Serialize() const;
    static Block Deserialize(const std::string& data);

};

struct NodeStats
{
    uint64_t transactionsGenerated;
    uint64_t transactionsCommitted;
    uint64_t blocksCreated;
    uint64_t blocksFinalized;
    uint64_t messagesSent;
    uint64_t messagesReceived;
    uint64_t maliciousActions;
    double   energyConsumed;
    uint64_t bytesSent;            ///< UDP payload + 12-byte header, all datagrams
    uint64_t fragmentsSent;        ///< datagrams of type MSG_FRAGMENT
    uint64_t fragmentedMessages;   ///< messages that had to be fragmented
    uint64_t ppBroadcasts;         ///< Pre-Prepares broadcast (as primary)
    uint64_t ppFragmentsPerCopy;   ///< sum over Pre-Prepares of datagrams per copy
    uint64_t ppBytesPerCopy;       ///< sum over Pre-Prepares of bytes per copy
    uint64_t messagesReassembled;  ///< fragmented messages completed at receiver
    uint64_t fragmentsIncomplete;  ///< partial messages discarded (lost fragment)

    NodeStats()
        : transactionsGenerated(0),
          transactionsCommitted(0),
          blocksCreated(0),
          blocksFinalized(0),
          messagesSent(0),
          messagesReceived(0),
          maliciousActions(0),
          energyConsumed(0.0),
          bytesSent(0),
          fragmentsSent(0),
          fragmentedMessages(0),
          ppBroadcasts(0),
          ppFragmentsPerCopy(0),
          ppBytesPerCopy(0),
          messagesReassembled(0),
          fragmentsIncomplete(0)
    {}
};

class QChainNode : public Application
{
public:
    static TypeId GetTypeId(void);

    QChainNode();
    virtual ~QChainNode() noexcept;

    void SetNodeId(uint32_t id);
    void SetNodeType(NodeType type);
    void SetTotalNodes(uint32_t total);
    void SetMalicious(bool m);
    void SetupPeer(uint32_t peerId, Ipv4Address address);

    uint32_t  GetNodeId() const;
    NodeStats GetStats()  const;

    /**
     * Close the round still open when the simulation stops, and (on the
     * logging node only) print the eligibility run summary.
     * Called from main() after Simulator::Run().
     */
    void FinishRun();

    /** Hash of each block in this node's chain, index 0 = height 1. */
    std::vector<std::string> GetChainHashes() const;

    /** Number of blocks this node rejected because previousHash != its tip. */
    uint64_t GetPrevHashRejects() const;

    /** Number of Pre-Prepares rejected because the creator was not the scheduled primary. */
    uint64_t GetOutOfTurnRejects() const;

    /** True if this node was installed as Byzantine. */
    bool IsMalicious() const;

protected:
    virtual void StartApplication();
    virtual void StopApplication();

private:
    // TX generation + gossip
    void GenerateTransaction();
    std::string GenerateFalconSignature(const std::string& data,
                                        bool chargeEnergy = true);
    /** Data a transaction signature covers (see FullSignatures). */
    std::string TxSignData(const Transaction& tx) const;
    bool VerifyFalconSignature(const std::string& data, const std::string& signature);

    // Kafka ordering (natural fill + Kafka padding)
    void OrderTransactions();

    // PBFT consensus
    void StartConsensusRound();
    void SelectPrimary();
    void PrePreparePhase();
    void PreparePhase(const Block& block);
    void CommitPhase(const Block& block);
    void FinalizeBlock(const Block& block);

    // Network
    void SendTo(uint32_t peerId, MessageType type, const std::string& payload);
    void Broadcast(MessageType type, const std::string& payload);
    void HandleRead(Ptr<Socket> socket);
    /** Send one datagram (header + payload) and update byte counters. */
    bool SendDatagram(Ipv4Address to, MessageType type, const std::string& payload);
    /** Store one fragment; returns true and fills `type`/`whole` when complete. */
    bool Reassemble(uint32_t fromIp, const std::string& frag,
                    MessageType& type, std::string& whole);
    void ProcessMessage(uint32_t senderId, MessageType type, const std::string& payload);

    // Energy
    // double CalculateFalconEnergyCost();

    bool m_useFalcon;
    bool m_quantumAttackActive;

    void PrePreparePhaseDelayed(); // called after crypto signing delay elapses
    // void ApplyVerificationDelay(const Block& block); // replicas call this

    void ActivateQuantumAttack();
    void SampleMetrics();

    double   m_quantumAttackTime;    // 0 = disabled
    double   m_sampleInterval;       // metrics sampling period (s)
    uint64_t m_txCommittedWindow;    // txs committed since last sample
    double   m_windowStart;
    std::string m_attackOutputFile;
    EventId  m_metricsEvent;

private:
    uint32_t  m_nodeId;
    NodeType  m_nodeType;
    bool      m_isMalicious; 
    uint32_t  m_totalNodes;

    Ptr<Socket> m_socket;
    uint16_t    m_port;

    std::map<uint32_t, Ipv4Address> m_peers;
    std::vector<uint32_t>           m_committee;

    std::map<std::string, Block>    m_pendingBlocks;
    std::vector<Block>              m_blockchain;

    std::deque<Transaction>         m_orderedTransactions;
    std::queue<Transaction>         m_transactionPool;

    uint64_t m_viewNumber;
    uint32_t m_primaryNode;

    std::map<std::string, uint32_t> m_prepareVotes;
    std::map<std::string, uint32_t> m_commitVotes;

    NodeStats m_stats;

    std::map<std::string, double>   m_blockProposalTime; // t₃ per block hash

    uint32_t m_transactionsPerRound; // Kafka batch size (txCount per block)
    Time     m_roundInterval;        // PBFT round interval (τ)

    uint32_t m_maxMempoolSize;
    bool     m_clearMempool;
    uint32_t m_gossipFanout;         // number of random peers to gossip each tx to
    std::string m_outputFile;

    // Crypto timing constants (seconds)
    static constexpr double kFalconSignMs   = 0.000200; // 0.2 ms per Falcon-512 sign
    static constexpr double kEcdsaSignMs    = 0.000050; // 0.05 ms per ECDSA sign
    static constexpr double kFalconVerifyMs = 0.000150; // 0.15 ms per Falcon-512 verify
    static constexpr double kEcdsaVerifyMs  = 0.000040; // 0.04 ms per ECDSA verify

    // Signature surrogate sizes (bytes) — Table 3.1
    static constexpr size_t kFalconSigBytes   = 666;
    static constexpr size_t kEcdsaSigBytes    = 64;

    // Per-signature energy (Wh) — Equation 2.19
    static constexpr double kFalconSignEnergy = 0.000005;   // 5 uWh
    static constexpr double kEcdsaSignEnergy  = 0.000001;   // 1 uWh

    double   m_cryptoSignDelay;   // accumulated signing delay (seconds) for this round
    double   m_cryptoVerifyDelay; // accumulated verify delay (seconds) for this round
   
    // Byzantine fault model — Section 2.3.1.1(ii)
    static constexpr double kMaliciousActionProb = 0.15;

    double CompressBlock(const std::string& serialized, std::string& compressed);

    /* Application-level fragmentation (messages > 65,507-byte UDP limit) */
    static constexpr size_t kUdpMaxPayload = 65507; ///< IPv4 UDP datagram limit
    static constexpr size_t kSeqTsHeader   = 12;    ///< SeqTsHeader bytes
    static constexpr size_t kFragChunk     = 65000; ///< payload bytes per fragment
    bool     m_fragmentation;   ///< split oversize messages (else: send fails)
    bool     m_fullSigs;        ///< every tx signed, binary signatures
    bool     m_propCols;        ///< append proposal-anchored CSV columns
    double   m_pacingBps;       ///< sender pacing rate for fragments (bit/s)
    Time     m_nextFragSend;    ///< earliest time the next fragment may leave
    uint64_t m_fragMsgSeq;      ///< per-sender message id for fragments
    /** Partially received fragmented message. */
    struct FragBuf
    {
        MessageType type;
        uint32_t    count;
        uint32_t    have;
        double      firstSeen;
        std::vector<std::string> parts;
    };
    std::map<std::pair<uint32_t, uint64_t>, FragBuf> m_fragBufs;
    int m_zstdLevel;

    EventId m_roundEvent;
    EventId m_transactionEvent;

    Ptr<UniformRandomVariable> m_rand;

    /* -----------------------------------------------------------------
     * ELIGIBILITY-FILTERED PRIMARY SELECTION (Section 3.4.1.6,
     * Equations 3.24 - 3.29). Every node keeps this state locally and
     * derives E(r) only from what it observed itself, so no extra message
     * is exchanged to agree on E(r).
     * ----------------------------------------------------------------- */

    /** What this node observed about one closed round. */
    struct RoundRecord
    {
        uint64_t round;                    ///< view number r
        uint32_t primary;                  ///< scheduled primary of round r
        bool     invalidProposal;          ///< I: Pre-Prepare failed verification
        bool     missedProposal;           ///< M: no valid Pre-Prepare by deadline (Eq 3.25)
        bool     committed;                ///< Commit quorum seen for one digest (used by L)
        bool     appended;                 ///< this node's own chain grew this round
        std::map<uint32_t, uint32_t> conflicts; ///< C: node -> conflicting votes seen
    };

    // Parameters (attributes; CLI flags in qchain-simulator.cc)
    bool     m_eligibility;   ///< enable Eq 3.24 (false = Eq 3.9 exactly)
    uint32_t m_eligW;         ///< sliding window W (rounds)
    double   m_eligTheta;     ///< flag threshold theta (Eq 3.27)
    double   m_eligW1;        ///< weight of I(v) (Eq 3.26)
    double   m_eligW2;        ///< weight of C(v) (Eq 3.26)
    double   m_eligW3;        ///< weight of M(v) (Eq 3.26)
    uint32_t m_eligK;         ///< exclusion length K (rounds)
    double   m_eligLmin;      ///< minimum success ratio Lmin (Eq 3.29)
    double   m_eligAlpha;     ///< deadline factor alpha (Eq 3.25)
    std::string m_byzMode;      ///< Byzantine behaviour: tamper|withhold|equivocate
    std::string m_roundLogFile; ///< per-round CSV (written by logging node)
    std::string m_hashLogFile;  ///< per-node per-round E(r) hash CSV

    // Per-round observation state (reset in OpenRound)
    double   m_roundStart;          ///< t_start(r)
    bool     m_roundOpen;           ///< a round is in progress
    bool     m_curInvalid;          ///< invalid Pre-Prepare seen this round
    bool     m_curValidOnTime;      ///< valid Pre-Prepare seen by T_deadline
    size_t   m_chainLenAtStart;     ///< m_blockchain.size() at t_start(r)
    double   m_curFinality;         ///< finality (s) of the block committed this round
    double   m_curTps;              ///< TPS of the block committed this round
    std::map<uint32_t, uint32_t> m_curConflicts; ///< C events this round
    /** First digest each sender voted for, per (phase, sender) this round. */
    std::map<std::pair<uint32_t, uint32_t>, std::string> m_curVoteDigest;
    /** Distinct senders of Prepare / Commit votes per digest, this round. */
    std::map<std::string, std::set<uint32_t>> m_curPrepSenders;
    std::map<std::string, std::set<uint32_t>> m_curCommitSenders;
    bool     m_curCommitCert;       ///< a Commit quorum was seen this round

    std::deque<RoundRecord>       m_history;     ///< last W closed rounds
    std::map<uint32_t, uint64_t>  m_lastFlagged; ///< node -> last round it was flagged
    std::set<uint32_t>            m_excluded;    ///< N \ E(r) for the current round

    // Run summary (logging node)
    uint64_t m_roundsClosed;
    uint64_t m_roundsCommitted;
    double   m_sumFinality;
    double   m_sumTps;
    uint64_t m_prevHashRejects;     ///< blocks rejected by the chain-linkage check
    uint64_t m_outOfTurnRejects;    ///< Pre-Prepares rejected: sender not scheduled primary

    /** Reset per-round observations at t_start(r). */
    void OpenRound();
    /** Record round r into the window and update flags (Eq 3.26, 3.27). */
    void CloseRound();
    /** Fault score F(v) over the window (Eq 3.26). */
    double FaultScore(uint32_t v) const;
    /** Success ratio L(v) over the window (Eq 3.29). */
    double SuccessRatio(uint32_t v) const;
    /** Build N \ E(r) for round r (Eq 3.24b with invariant Eq 3.28). */
    void ComputeEligibleSet(uint64_t r);
    /** Log and cross-check the hash of E(r) (requirement 8). */
    void CheckEligibleSetAgreement(uint64_t r);
    /** Record a vote and detect a conflicting digest (C). */
    void RecordVote(uint32_t phase, uint32_t sender, uint64_t view,
                    const std::string& digest);
    /** Build a Prepare/Commit payload "digest|senderId|view". */
    std::string VotePayload(const std::string& digest) const;
    /** Parse a vote payload; returns false if malformed. */
    static bool ParseVote(const std::string& payload, std::string& digest,
                          uint32_t& sender, uint64_t& view);
};

} // namespace ns3

#endif // QCHAIN_NODE_H