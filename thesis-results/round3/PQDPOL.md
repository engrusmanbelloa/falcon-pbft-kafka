# PQ-DPoL reference implementation: TPS, node count, link rate, delay

**Source:**
- Repository: `https://github.com/amdjd0704/pq-dpol`. It has a single commit, `9a9cf5ee` ("Update CMakeLists.txt", 29 Oct 2024), cloned unchanged.
- The protocol code is in `ns-3-dev/src/applications/model/dpol-node.cc`, `model/block.cc` and `helper/network-helper.cc`.
- The experiment driver is `ns-3-dev/scratch/blockchain-simulator.cc`.
- Paths below are relative to `ns-3-dev/`. Nothing in their code was changed.

## How PQ-DPoL computes TPS: it doesn't, in this code

There is no TPS or throughput calculation anywhere in the repository:
- A case-insensitive search for `tps`, `throughput`, `tx/s` and `per second` over `dpol-node.cc/.h`, `network-helper.cc/.h` and `scratch/` returns nothing.
- No CSV or results file is written.
- The only timing output is a log line printed when a producer creates its next block, at `src/applications/model/dpol-node.cc:455-457`:
  ```cpp
  455  printf("\nID %d BLOCK %d \n",m_id,index);
  456          double currentTime = Simulator::Now().GetSeconds();
  457          NS_LOG_UNCOND("Current simulation time: " << currentTime << " seconds");
  ```

So the PQ-DPoL paper's TPS values must have been computed outside this code, presumably as transactions per block times blocks over elapsed simulation time, read from those log lines. The method is not in the repository. It cannot be confirmed whether it matches Eq 3.48 (tx / (finality + signing delay), per block), and it very likely doesn't: Eq 3.48 is a per-block rate, while a log-based count gives a system rate.

Two variables that look like load parameters are set but never read: `tx_size = 1000` and `tx_speed = 1000` (`dpol-node.cc:273-274`, declared at lines 52-53).

## Node count

| Item | File:line | Value |
|---|---|---|
| Nodes in the experiment | `scratch/blockchain-simulator.cc:72` `int N = 100;` | **100** |
| Global node count | `src/applications/model/dpol-node.cc:78` `int node_num = 100;` | 100 |
| Block producers (delegates) | `dpol-node.cc:79` `int producer_num = 33;` | 33 |
| Votes required | `dpol-node.cc:80` `int vote_num = (int)producer_num/3;` | 11 |

## Link rate, delay and topology

| Item | File:line | Value |
|---|---|---|
| Link data rate | `scratch/blockchain-simulator.cc:26` `pointToPoint.SetDeviceAttribute ("DataRate", StringValue ("3Mbps"));` | **3 Mbit/s** |
| Link propagation delay | `scratch/blockchain-simulator.cc:27` `pointToPoint.SetChannelAttribute ("Delay", StringValue ("3ms"));` | **3 ms** |
| Topology | `scratch/blockchain-simulator.cc:37-52`: one point-to-point link per node pair (j < i) | full mesh, 4,950 links |
| Application send delay | `dpol-node.cc:67-69` `getRandomDelay() { return ((rand() % 3) * 1.0 + 3) / 1000; }`, applied to every send to every peer (`:669-670`) and before each block (`:463-464`) | 3, 4 or 5 ms |
| Block-proposal timeout | `dpol-node.cc:275` `timeout = 0.1;`, used at `:616` | 100 ms |
| Simulated time | `scratch/blockchain-simulator.cc:55-56` `Start(Seconds(0.0))`, `Stop(Seconds(10.0))` | 10 s |
| Transport | `dpol-node.cc:281-289`, UDP socket on port 7071 | UDP |

For comparison, Q-Chain uses 20 nodes on a 100 Mbit/s CSMA bus with 6.56 us delay (mesh), or 100 Mbit/s point-to-point links with 2 ms delay (star and ring). The two simulators therefore differ in node count (100 vs 20) and link rate (3 vs 100 Mbit/s), and per-message delays differ by about three orders of magnitude.

## Other points relevant to the comparison

These are reported as found; nothing was changed.

1. **Block size and fragmentation.**
   - `block.cc:14` sets `blockSize = 500000` bytes per block.
   - `SendBlock` (`dpol-node.cc:676-715`) Snappy-compresses the serialised block (`CompressData`, `:246-253`) and splits it into pieces of `maxPacketSize = 600000` (`:684`).
   - That is larger than the 65,507-byte UDP datagram limit, so any piece over 65,507 bytes is refused by the ns-3 UDP socket. The return value of `socketClient->Send(p)` (`:99`) is not checked.
2. **Transaction verification is disabled.** At `dpol-node.cc:401` the code reads `uint8_t verify =1;//VerifyTxs(tempBlock);`.
   - The Falcon-512 signatures themselves are real liboqs signatures (`OQS_SIG_alg_falcon_512`, `:141`, `:209`, `:237`).
   - But replicas never verify them, so verification cost is absent from their timings.
3. **The received block is deserialised from the compressed bytes.** At `dpol-node.cc:394-397`, `DecompressData` is called, but its result (`decompressedData`) is unused, and `DeserializeBlock` is applied to `m_receivedPacketsVector`, the still-compressed data.
4. **The mempool size parameters are never set.**
   - `Network::Network()` (`block.cc:10-19`) sets only `blockSize`, `prevHashSize` and `txStorage`.
   - `numTxs`, `maxTxItemSize` and `numNodes` (`block.h:62-64`) are never assigned. `network` is a static object (`dpol-node.cc:85`), so they are zero-initialised.
   - As committed, `InitializeMempool` (`:172-176`) therefore creates 0 transactions, `GetPendingTxs` prints "Memory Pool is empty" and returns an empty block, and `GenerateTx` (`:186`) would divide by zero if called.
   - The published results must have been produced with values not in the repository.

**For the thesis.** The PQ-DPoL TPS baseline in Tables 4.1-4.3 is taken from the paper, not from this code. Its definition cannot be checked against Eq 3.48, and the paper's network (100 nodes, 3 Mbit/s, 3 ms plus 3-5 ms per send) is not the network Q-Chain is evaluated on. The comparison should say so.
