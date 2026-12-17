#ifndef QCHAIN_HELPER_H
#define QCHAIN_HELPER_H

#include "ns3/object-factory.h"
#include "ns3/node-container.h"
#include "ns3/application-container.h"
#include "ns3/ipv4-address.h"

#include "qchain-node.h"

#include <vector>
#include <string>

namespace ns3 {

class QChainHelper
{
public:
    QChainHelper(uint16_t port = 5000);

    // ================================
    // Core NS-3 Install Function
    // ================================
    ApplicationContainer Install(NodeContainer nodes);

    // ================================
    // Configuration APIs
    // ================================

    void SetAttribute(std::string name, const AttributeValue &value);

    // Stake / role configuration
    void SetStakeDistribution(const std::vector<double>& stakes);
    void SetNodeTypes(const std::vector<NodeType>& types);

    // Malicious nodes
    void SetMaliciousNodes(const std::vector<uint32_t>& maliciousIds);

    // Falcon / PQ mode selection
    void SetFalconMode(bool enabled);
    void SetPqAlgorithm(const std::string& algo);

    // Optional: topology hint (for simulation logic)
    void SetTopologyType(const std::string& topology);

    // Peer setup (fully connected or custom later)
    // void SetupPeerConnections();                                  // legacy, mesh only
    void SetupPeerConnections(const std::vector<Ipv4Address>& addrs);

    // Stats collection
    std::map<uint32_t, NodeStats> GetNodeStatistics() const;

    /**
     * Close each node's last open round and print the eligibility summary.
     * Call after Simulator::Run() and before Simulator::Destroy().
     */
    void FinishRun();

private:
    ObjectFactory m_factory;

    uint16_t m_port;

    std::vector<Ptr<QChainNode>> m_nodes;

    // Configuration storage
    std::vector<double> m_stakes;
    std::vector<NodeType> m_types;
    std::vector<uint32_t> m_maliciousIds;

    std::string m_topology;
    std::string m_pqAlgorithm;
    bool m_falconMode;

};

} // namespace ns3

#endif // QCHAIN_HELPER_H