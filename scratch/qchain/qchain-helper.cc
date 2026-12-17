#include "qchain-helper.h"
#include "qchain-node.h"

#include "ns3/log.h"
#include "ns3/random-variable-stream.h"
#include "ns3/uinteger.h"
#include "ns3/string.h"
#include "ns3/double.h"

#include <algorithm>
#include <set>

namespace ns3 {

NS_LOG_COMPONENT_DEFINE("QChainHelper");

QChainHelper::QChainHelper(uint16_t port)
    : m_port(port),
      m_topology("mesh"),
      m_pqAlgorithm("falcon"),
      m_falconMode(true)
{
    m_factory.SetTypeId(QChainNode::GetTypeId());
}

/* =========================================================
 * ATTRIBUTE SETTER
 * ========================================================= */
void QChainHelper::SetAttribute(std::string name, const AttributeValue &value)
{
    m_factory.Set(name, value);
}

/* =========================================================
 * INSTALL NODES
 * ========================================================= */
ApplicationContainer QChainHelper::Install(NodeContainer nodes)
{
    ApplicationContainer apps;

    Ptr<UniformRandomVariable> rand = CreateObject<UniformRandomVariable>();

    m_nodes.clear();
    m_nodes.resize(nodes.GetN());

    for (uint32_t i = 0; i < nodes.GetN(); i++)
    {
        Ptr<Node> nsNode = nodes.Get(i);

        Ptr<QChainNode> app = m_factory.Create<QChainNode>();

        app->SetNodeId(i);

        app->SetTotalNodes(nodes.GetN());

        // -----------------------------
        // Node Type Assignment
        // -----------------------------
        // NodeType type = NODE_NORMAL;

        // if (std::find(m_maliciousIds.begin(),
        //               m_maliciousIds.end(),
        //               i) != m_maliciousIds.end())
        // {
        //     type = NODE_MALICIOUS;
        // }
        // else if (!m_types.empty() && i < m_types.size())
        // {
        //     type = m_types[i];
        // }

        // app->SetNodeType(type);

        // -----------------------------
        // Node Type Assignment
        //
        // m_isMalicious is a persistent designation set once at install time.
        // m_nodeType is overwritten every round by SelectPrimary() to record
        // the per-round role, so the Byzantine designation must be held
        // separately or it is erased before it can be acted on.
        // -----------------------------
        bool isMal = std::find(m_maliciousIds.begin(),
                               m_maliciousIds.end(),
                               i) != m_maliciousIds.end();

        app->SetMalicious(isMal);

        NodeType type = NODE_NORMAL;
        if (isMal)
            type = NODE_MALICIOUS;
        else if (!m_types.empty() && i < m_types.size())
            type = m_types[i];

        app->SetNodeType(type);

        // -----------------------------
        // Install Application
        // -----------------------------
        nsNode->AddApplication(app);
        apps.Add(app);

        m_nodes[i] = app;
    }

    return apps;
}

/* =========================================================
 * STAKE DISTRIBUTION (optional future use)
 * ========================================================= */
void QChainHelper::SetStakeDistribution(const std::vector<double>& stakes)
{
    (void)stakes; // placeholder (not used in current node logic)
}

/* =========================================================
 * NODE TYPES
 * ========================================================= */
void QChainHelper::SetNodeTypes(const std::vector<NodeType>& types)
{
    m_types = types;
}

/* =========================================================
 * MALICIOUS NODES
 * ========================================================= */
void QChainHelper::SetMaliciousNodes(const std::vector<uint32_t>& maliciousIds)
{
    m_maliciousIds = maliciousIds;
}

/* =========================================================
 * FALCON MODE
 * ========================================================= */
void QChainHelper::SetFalconMode(bool enabled)
{
    m_falconMode = enabled;
}

/* =========================================================
 * PQ ALGORITHM
 * ========================================================= */
void QChainHelper::SetPqAlgorithm(const std::string& algo)
{
    m_pqAlgorithm = algo;
}

/* =========================================================
 * TOPOLOGY TYPE
 * ========================================================= */
void QChainHelper::SetTopologyType(const std::string& topology)
{
    m_topology = topology;
}

/* =========================================================
 * PEER CONNECTION SETUP
 * ========================================================= */
// void QChainHelper::SetupPeerConnections()
// {
//     for (uint32_t i = 0; i < m_nodes.size(); i++)
//     {
//         for (uint32_t j = 0; j < m_nodes.size(); j++)
//         {
//             if (i == j) continue;

//             // simple deterministic addressing for simulation
//             std::string ip = "10.0.0." + std::to_string(j + 1);
//             Ipv4Address addr(ip.c_str());

//             m_nodes[i]->SetupPeer(j, addr);
//         }
//     }

//     NS_LOG_INFO("QChainHelper: Peer connections established for "
//                 << m_nodes.size() << " nodes");
// }
void QChainHelper::SetupPeerConnections(const std::vector<Ipv4Address>& addrs)
{
    for (uint32_t i = 0; i < m_nodes.size(); i++)
        for (uint32_t j = 0; j < m_nodes.size(); j++)
            if (i != j)
                m_nodes[i]->SetupPeer(j, addrs[j]);

    NS_LOG_INFO("QChainHelper: peer connections established for "
                << m_nodes.size() << " nodes");
}

/* =========================================================
 * STATISTICS COLLECTION
 * ========================================================= */
std::map<uint32_t, NodeStats> QChainHelper::GetNodeStatistics() const
{
    std::map<uint32_t, NodeStats> stats;

    for (uint32_t i = 0; i < m_nodes.size(); i++)
    {
        if (m_nodes[i])
        {
            stats[i] = m_nodes[i]->GetStats();
        }
    }

    return stats;
}

/* =========================================================
 * END OF RUN (eligibility bookkeeping + summary)
 * ========================================================= */
void QChainHelper::FinishRun()
{
    for (auto& n : m_nodes)
        if (n)
            n->FinishRun();

    // Chain consistency (safety) check: at every height, do all nodes that
    // hold a block there hold the SAME block? A height with two different
    // hashes is a fork. Also report chain lengths and linkage rejections.
    size_t maxH = 0, minH = SIZE_MAX;
    uint64_t rejects = 0, outOfTurn = 0;
    std::vector<std::vector<std::string>> chains;
    for (auto& n : m_nodes)
    {
        chains.push_back(n->GetChainHashes());
        maxH = std::max(maxH, chains.back().size());
        minH = std::min(minH, chains.back().size());
        rejects += n->GetPrevHashRejects();
        outOfTurn += n->GetOutOfTurnRejects();
    }
    uint32_t forkHeights = 0;
    for (size_t h = 0; h < maxH; ++h)
    {
        std::set<std::string> seen;
        for (auto& c : chains)
            if (h < c.size())
                seen.insert(c[h]);
        if (seen.size() > 1)
            forkHeights++;
    }
    NS_LOG_UNCOND("CHAIN_CHECK nodes=" << chains.size()
                  << " min_height=" << minH << " max_height=" << maxH
                  << " fork_heights=" << forkHeights
                  << " prev_hash_rejects=" << rejects
                  << " out_of_turn_rejects=" << outOfTurn);

    // Wire accounting (fragmentation, Table 4.5 revision): totals over nodes.
    NodeStats t;
    for (auto& n : m_nodes)
    {
        NodeStats st = n->GetStats();
        t.messagesSent        += st.messagesSent;
        t.bytesSent           += st.bytesSent;
        t.fragmentsSent       += st.fragmentsSent;
        t.fragmentedMessages  += st.fragmentedMessages;
        t.ppBroadcasts        += st.ppBroadcasts;
        t.ppFragmentsPerCopy  += st.ppFragmentsPerCopy;
        t.ppBytesPerCopy      += st.ppBytesPerCopy;
        t.messagesReassembled += st.messagesReassembled;
        t.fragmentsIncomplete += st.fragmentsIncomplete;
    }
    NS_LOG_UNCOND("WIRE_STATS datagrams=" << t.messagesSent
                  << " bytes_sent=" << t.bytesSent
                  << " fragments_sent=" << t.fragmentsSent
                  << " fragmented_msgs=" << t.fragmentedMessages
                  << " preprepares=" << t.ppBroadcasts
                  << " frags_per_preprepare="
                  << (t.ppBroadcasts ? (double)t.ppFragmentsPerCopy / t.ppBroadcasts : 0.0)
                  << " preprepare_bytes="
                  << (t.ppBroadcasts ? (double)t.ppBytesPerCopy / t.ppBroadcasts : 0.0)
                  << " reassembled=" << t.messagesReassembled
                  << " incomplete=" << t.fragmentsIncomplete);
}

} // namespace ns3