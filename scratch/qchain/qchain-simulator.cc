#include "ns3/core-module.h"
#include "ns3/network-module.h"
#include "ns3/internet-module.h"
#include "ns3/point-to-point-module.h"
#include "ns3/csma-module.h"
#include "ns3/applications-module.h"
#include "ns3/config.h"
#include "ns3/ipv4-interface-container.h"
#include "ns3/ipv4-global-routing-helper.h"
#include "ns3/neighbor-cache-helper.h"
#include <sstream>
#include <vector>

#include "qchain-node.h"
#include "qchain-helper.h"

using namespace ns3;

NS_LOG_COMPONENT_DEFINE("QChainSimulator");

int main(int argc, char *argv[])
{
    // Default specs aligned with the pbft-kafka model
    uint32_t numNodes = 20; 
    double simTime = 300.0;
    std::string topology = "mesh";
    uint32_t txCount = 15; // Dynamic parameter for benchmarking

    double roundInterval = 3.0;
    uint32_t maxMempool = 50000;
    bool clearMempool = true; // Default to true for my PQ-DPoL baseline
    uint32_t gossipFanout = 3; // Default gossip fanout
    bool useFalcon = true; // Default to true for PQ-DPoL baseline
    bool quantumAttackActive = false; // Default to false for baseline simulation
    bool byzantineEnabled = true;

    double falconSignMs  = 0.200;
    double ecdsaSignMs   = 0.050;

    double quantumAttackTime = 0.0;
    double sampleInterval    = 30.0;
    std::string attackOutputFile = "quantum_attack_timeseries.csv";

    // Eligibility-filtered primary selection (Section 3.4.1.6)
    bool     eligibility = false;   // false = Eq 3.9 round robin, exactly
    uint32_t eligW       = 50;      // window W (rounds)
    double   eligTheta   = 0.5;     // theta (Eq 3.27)
    double   eligW1      = 1.0;     // weight of I(v)
    double   eligW2      = 3.0;     // weight of C(v)
    double   eligW3      = 1.0;     // weight of M(v)
    uint32_t eligK       = 50;      // exclusion length K (rounds)
    double   eligLmin    = 0.6;     // Lmin (Eq 3.29)
    double   eligAlpha   = 0.5;     // alpha (Eq 3.25)
    std::string byzMode      = "tamper"; // tamper | withhold | equivocate
    std::string roundLogFile = "";  // per-round CSV (empty = off)
    std::string hashLogFile  = "";  // per-node E(r) hash CSV (empty = off)
    bool fragmentation       = true;   // split messages > UDP limit
    bool fullSigs            = false;  // every tx signed, binary signatures
    bool propCols            = false;  // proposal-anchored CSV columns
    double pacingRate        = 80e6;   // fragment pacing (bit/s), 80% of link

    // --- ADD DEFAULT OUTPUT FILE ---
    std::string outputFile = "pbft_benchmark_data.csv";

    CommandLine cmd;
    cmd.AddValue("nodes", "Number of nodes", numNodes);
    cmd.AddValue("time", "Simulation time", simTime);
    cmd.AddValue("topology", "Topology: mesh/star/ring", topology);
    cmd.AddValue("txCount", "Transactions per round (x-axis 3-19)", txCount);
    cmd.AddValue("roundInterval", "Round interval in seconds", roundInterval);
    cmd.AddValue("maxMempool", "Mempool cap", maxMempool);
    cmd.AddValue("clearMempool", "Drop leftover txs to fix queue delay", clearMempool);
    cmd.AddValue("outputFile", "Target CSV file", outputFile);
    cmd.AddValue("gossipFanout", "Gossip peers per tx (0=off)", gossipFanout);
    cmd.AddValue("UseFalcon", "Use Falcon-512 instead of ECDSA", useFalcon);
    cmd.AddValue("QuantumAttackActive", "Simulate Shor's algorithm breaking ECDSA", quantumAttackActive);
    cmd.AddValue("falconSignMs", "Falcon-512 sign latency per tx (ms)", falconSignMs);
    cmd.AddValue("ecdsaSignMs",  "ECDSA sign latency per tx (ms)",      ecdsaSignMs);
    cmd.AddValue("quantumAttackTime", "Time (s) to activate Shor's attack", quantumAttackTime);
    cmd.AddValue("sampleInterval",    "TPS sampling interval (s)",          sampleInterval);
    cmd.AddValue("attackOutputFile",  "Attack time-series CSV",             attackOutputFile);
    cmd.AddValue("byzantine", "Enable Byzantine node behaviour", byzantineEnabled);   
    cmd.AddValue("eligibility", "Eligibility-filtered primary selection (Eq 3.24)", eligibility);
    cmd.AddValue("W",     "Eligibility window W (rounds)",            eligW);
    cmd.AddValue("theta", "Fault-score threshold theta (Eq 3.27)",    eligTheta);
    cmd.AddValue("w1",    "Weight of invalid proposals I(v)",         eligW1);
    cmd.AddValue("w2",    "Weight of conflicting votes C(v)",         eligW2);
    cmd.AddValue("w3",    "Weight of missed proposals M(v)",          eligW3);
    cmd.AddValue("K",     "Exclusion length K (rounds)",              eligK);
    cmd.AddValue("Lmin",  "Minimum success ratio Lmin (Eq 3.29)",     eligLmin);
    cmd.AddValue("alpha", "Proposal deadline factor alpha (Eq 3.25)", eligAlpha);
    cmd.AddValue("byzMode", "Byzantine behaviour: tamper|withhold|equivocate", byzMode);
    cmd.AddValue("roundLog", "Per-round CSV file (empty = off)",      roundLogFile);
    cmd.AddValue("fragment", "Fragment messages > 65,507 B (UDP limit)", fragmentation);
    cmd.AddValue("fullSigs", "Every tx signed (incl. Kafka), binary signatures", fullSigs);
    cmd.AddValue("propCols", "Append proposal-anchored finality/TPS/latency columns", propCols);
    cmd.AddValue("pacingRate", "Fragment pacing rate (bit/s)", pacingRate);
    cmd.AddValue("hashLog",  "Per-node E(r) hash CSV (empty = off)",  hashLogFile);
    cmd.Parse(argc, argv);

    LogComponentEnable("QChainSimulator", LOG_LEVEL_INFO);
    // LogComponentEnable("QChainNode", LOG_LEVEL_INFO); // Uncomment to debug node-level events

    NodeContainer nodes;
    nodes.Create(numNodes);

    InternetStackHelper internet;
    internet.Install(nodes);

    // NetDeviceContainer devices;

    // if (topology == "mesh")
    // {
    //     CsmaHelper csma;
    //     csma.SetChannelAttribute("DataRate", StringValue("100Mbps"));
    //     csma.SetChannelAttribute("Delay", TimeValue(NanoSeconds(6560)));
    //     devices = csma.Install(nodes);
    // }
    // else
    // {
    //     PointToPointHelper p2p;
    //     p2p.SetDeviceAttribute("DataRate", StringValue("100Mbps"));
    //     p2p.SetChannelAttribute("Delay", StringValue("2ms"));

    //     for (uint32_t i = 0; i < numNodes - 1; i++)
    //     {
    //         NodeContainer pair = NodeContainer(nodes.Get(i), nodes.Get(i + 1));
    //         devices.Add(p2p.Install(pair));
    //     }
    // }

    // Ipv4AddressHelper ipv4;
    // ipv4.SetBase("10.0.0.0", "255.255.255.0");
    // // Ipv4InterfaceContainer interfaces = ipv4.Assign(devices);
    // ipv4.Assign(devices);

    NetDeviceContainer devices;
    std::vector<Ipv4Address> nodeAddr(numNodes);
    Ipv4AddressHelper ipv4;

    if (topology == "mesh")
    {
        // Fully connected CSMA segment: single-hop between any two nodes.
        CsmaHelper csma;
        csma.SetChannelAttribute("DataRate", StringValue("100Mbps"));
        csma.SetChannelAttribute("Delay", TimeValue(NanoSeconds(6560)));
        devices = csma.Install(nodes);

        ipv4.SetBase("10.0.0.0", "255.255.255.0");
        Ipv4InterfaceContainer ifc = ipv4.Assign(devices);
        for (uint32_t i = 0; i < numNodes; i++)
            nodeAddr[i] = ifc.GetAddress(i);
    }
    else if (topology == "star")
    {
        // Hub-and-spoke: node 0 is the hub. Spoke-to-spoke traffic is two hops
        // and the hub carries all n-1 links, so it becomes the bottleneck.
        PointToPointHelper p2p;
        p2p.SetDeviceAttribute("DataRate", StringValue("100Mbps"));
        p2p.SetChannelAttribute("Delay", StringValue("2ms"));

        for (uint32_t i = 1; i < numNodes; i++)
        {
            NetDeviceContainer d = p2p.Install(NodeContainer(nodes.Get(0), nodes.Get(i)));
            devices.Add(d);

            std::ostringstream subnet;
            subnet << "10.1." << i << ".0";
            ipv4.SetBase(subnet.str().c_str(), "255.255.255.0");
            Ipv4InterfaceContainer ifc = ipv4.Assign(d);

            if (i == 1) nodeAddr[0] = ifc.GetAddress(0);   // hub address
            nodeAddr[i] = ifc.GetAddress(1);
        }
    }
    else if (topology == "ring")
    {
        // Circular: node i links to (i+1) mod n. Mean path length ~n/4 hops.
        PointToPointHelper p2p;
        p2p.SetDeviceAttribute("DataRate", StringValue("100Mbps"));
        p2p.SetChannelAttribute("Delay", StringValue("2ms"));

        for (uint32_t i = 0; i < numNodes; i++)
        {
            uint32_t j = (i + 1) % numNodes;
            NetDeviceContainer d = p2p.Install(NodeContainer(nodes.Get(i), nodes.Get(j)));
            devices.Add(d);

            std::ostringstream subnet;
            subnet << "10.2." << i << ".0";
            ipv4.SetBase(subnet.str().c_str(), "255.255.255.0");
            Ipv4InterfaceContainer ifc = ipv4.Assign(d);

            nodeAddr[i] = ifc.GetAddress(0);
        }
    }
    else
    {
        NS_FATAL_ERROR("Unknown topology '" << topology
                       << "' — use mesh, star or ring");
    }

    // Star and ring need multi-hop forwarding; harmless for the single-hop mesh.
    Ipv4GlobalRoutingHelper::PopulateRoutingTables();

    // Warm-up fix: pre-populate every ARP cache with static entries for all
    // neighbours on every channel. Without this, the first unicast to a peer
    // waits for ARP resolution and ns-3 queues only PendingQueueSize = 3
    // packets meanwhile, so most fragments of a ~22 KB Pre-Prepare were
    // dropped in the first rounds. These entries are STATIC_AUTOGENERATED
    // (timeout Time::Max()), so they never expire - unlike learned ALIVE
    // entries, which expire after 120 s and would re-open the problem. No
    // packets and no simulated time are added.
    NeighborCacheHelper neighborCache;
    neighborCache.PopulateNeighborCache();

    QChainHelper helper(5000);

    // Adjusted round interval to match your τ = 3.0s specification
    // helper.SetAttribute("RoundInterval", TimeValue(Seconds(3.0))); 
    // helper.SetAttribute("TransactionsPerRound", UintegerValue(txCount));
    helper.SetAttribute("RoundInterval", TimeValue(Seconds(roundInterval))); 
    helper.SetAttribute("TransactionsPerRound", UintegerValue(txCount));
    helper.SetAttribute("MaxMempoolSize", UintegerValue(maxMempool));
    helper.SetAttribute("ClearMempool", BooleanValue(clearMempool));
    helper.SetAttribute("GossipFanout", UintegerValue(gossipFanout));
    helper.SetAttribute("OutputFile", StringValue(outputFile));
    helper.SetAttribute("UseFalcon", BooleanValue(useFalcon));
    helper.SetAttribute("QuantumAttackActive", BooleanValue(quantumAttackActive));
    helper.SetAttribute("QuantumAttackTime", DoubleValue(quantumAttackTime));
    helper.SetAttribute("SampleInterval",    DoubleValue(sampleInterval));
    helper.SetAttribute("AttackOutputFile",  StringValue(attackOutputFile));
    helper.SetAttribute("Eligibility",  BooleanValue(eligibility));
    helper.SetAttribute("EligW",        UintegerValue(eligW));
    helper.SetAttribute("EligTheta",    DoubleValue(eligTheta));
    helper.SetAttribute("EligW1",       DoubleValue(eligW1));
    helper.SetAttribute("EligW2",       DoubleValue(eligW2));
    helper.SetAttribute("EligW3",       DoubleValue(eligW3));
    helper.SetAttribute("EligK",        UintegerValue(eligK));
    helper.SetAttribute("EligLmin",     DoubleValue(eligLmin));
    helper.SetAttribute("EligAlpha",    DoubleValue(eligAlpha));
    if (byzMode != "tamper" && byzMode != "withhold" && byzMode != "equivocate")
        NS_FATAL_ERROR("Unknown --byzMode '" << byzMode
                       << "' - use tamper, withhold or equivocate");
    helper.SetAttribute("ByzantineMode", StringValue(byzMode));
    helper.SetAttribute("RoundLogFile", StringValue(roundLogFile));
    helper.SetAttribute("HashLogFile",  StringValue(hashLogFile));
    helper.SetAttribute("Fragmentation",  BooleanValue(fragmentation));
    helper.SetAttribute("FullSignatures", BooleanValue(fullSigs));
    helper.SetAttribute("PacingRate",     DoubleValue(pacingRate));
    helper.SetAttribute("PropColumns",    BooleanValue(propCols));

    // Byzantine fault bound: f = floor((n-1)/3), the maximum tolerable under
    // Equation (2.7). At n = 20 this gives f = 6, and the quorum of
    // floor(2n/3)+1 = 14 remains attainable by the 14 honest nodes.
    uint32_t f = (numNodes - 1) / 3;
    std::vector<uint32_t> malicious;

    if (byzantineEnabled)
    {
        for (uint32_t i = 0; i < f; i++)
            malicious.push_back(i);
        NS_LOG_INFO("Byzantine nodes enabled: f = " << f
                    << " (nodes 0.." << (f - 1) << ")");
    }
    else
    {
        NS_LOG_INFO("Byzantine nodes disabled: fault-free baseline run");
    }

    helper.SetMaliciousNodes(malicious);

    std::vector<NodeType> types(numNodes, NODE_NORMAL);
    uint32_t firstHonest = byzantineEnabled ? f : 0;
    if (firstHonest < numNodes) types[firstHonest] = NODE_PRIMARY;
    helper.SetNodeTypes(types);


    // std::vector<NodeType> types(numNodes, NODE_NORMAL);
    // types[3] = NODE_PRIMARY; // Shifted primary to node 3 since 0-2 are malicious
    // helper.SetNodeTypes(types);

    ApplicationContainer apps = helper.Install(nodes);
    helper.SetupPeerConnections(nodeAddr);

    apps.Start(Seconds(1.0));
    apps.Stop(Seconds(simTime));

    // Set UDP socket defaults for high-throughput simulation
    Config::SetDefault("ns3::UdpSocket::RcvBufSize", UintegerValue(100000000));
    Config::SetDefault("ns3::UdpSocket::IpTtl",      UintegerValue(64));

    NS_LOG_INFO("Starting pbft-kafka simulation with txCount=" << txCount << "...");

    for (uint32_t i = 0; i < numNodes; i++)
            NS_LOG_UNCOND("node " << i << " -> " << nodeAddr[i]);

    Simulator::Stop(Seconds(simTime));
    Simulator::Run();
    helper.FinishRun();   // close the last round, print ELIG_SUMMARY
    Simulator::Destroy();
    

    NS_LOG_INFO("========== SIMULATION FINISHED FOR TX=" << txCount << " ==========");

    return 0;
}