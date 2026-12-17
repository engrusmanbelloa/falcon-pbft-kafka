# Large Falcon blocks (Table 4.5): fragmentation and full signatures

## Answer: there is no crossover

With every transaction signed and blocks of every size actually delivered, **Falcon-512's TPS is below ECDSA's at every block size from 10 to 500 tx, in all 10 seeds**:
- Falcon is 8.5 % below ECDSA at 10 tx and 73.6 % below at 500 tx.
- The thesis's "+1.0 % at 250 tx" and "+27.2 % at 500 tx" (Falcon ahead) are not reproduced.
- The gap widens with block size, not narrows. A Falcon block is 6.2 times the size of an ECDSA block (360 KB against 58 KB at 500 tx), so it spends 6.2 times longer on the 100 Mbit/s bus, and that transmission time is part of finality.

Both schemes now commit 99 of 99 blocks at every size, with 0 forks and 0 lost fragmented messages in 200 runs.

## 2a. Application-level fragmentation (`qchain-node.cc`, `SendTo` / `Reassemble` / `HandleRead`)

**Sending.**
- A message that fits in one UDP datagram (payload + 12-byte SeqTs header <= 65,507 B) takes the unchanged path, now factored into `SendDatagram`.
- A larger message is split into `kFragChunk = 65,000`-byte pieces. Each piece is sent as a new message type, `MSG_FRAGMENT`, with the payload `msgId|index|count|origType|chunk`. `msgId` is a per-sender counter.

**Receiving.**
- `HandleRead` routes `MSG_FRAGMENT` to `Reassemble`, which buffers pieces per (sender IPv4 address, msgId), ignores duplicates, and calls `ProcessMessage` with the original type only when all `count` pieces are present.
- There is no retransmission. A partial message older than two rounds is discarded and counted as `incomplete`, which is equivalent to losing an IP fragment.

**Pacing.**
- Fragments are released no faster than `PacingRate`, as a blocking socket send would release them. Small messages are not paced.
- Without pacing, a 500-tx Falcon Pre-Prepare puts 19 peers x 6 pieces x ~45 IP frames into the interface queue at one instant, and the 1,000-packet queue drops most of them.
- The default is **80 Mbit/s** (80 % of the link). Pacing at the full 100 Mbit/s still lost fragments on the shared CSMA bus, because votes and gossip compete for it.
- Sensitivity, 500-tx Falcon, seed 1:

  | Pacing | Blocks committed | Mean TPS | Mean finality (ms) | Incomplete messages |
  |---|---|---|---|---|
  | 100 Mbit/s | 23 / 99 | 1,011 | 473.5 | 619 |
  | 80 Mbit/s (default) | 99 / 99 | 2,130 | 252.2 | 0 |
  | 50 Mbit/s | 99 / 99 | 2,007 | 338.5 | 0 |
  | 25 Mbit/s | 99 / 99 | 1,405 | 621.9 | 0 |

  The conclusion (Falcon below ECDSA) holds at every rate. The absolute Falcon numbers at >= 100 tx depend on this modelling choice.

**Counting.**
- **Bandwidth.** Every datagram, fragment or not, is counted in `bytes_sent` and `messagesSent`. The `WIRE_STATS` line in `stdout.txt` reports datagrams, bytes, fragments, fragmented messages, fragments per Pre-Prepare, Pre-Prepare size, reassembled and incomplete messages.
- **Finality.** Pieces occupy the bus, so they delay the votes and therefore t4. A replica sets its t3 (receipt time) only when the Pre-Prepare is complete, as it did before for an IP-fragmented datagram. The table below therefore also gives finality anchored at the primary's proposal time t3 (Eq 3.49), which includes the full time the Pre-Prepare spends on the wire. It is computed per height as `time - min(time - finality)`; the minimum is the primary's own row.

**Flags.** `--fragment` (default `true`) and `--pacingRate` (default `80e6`). Fragmentation is on by default because it changes only messages that previously failed to send (see 2c).

## 2b. Every transaction signed (`--fullSigs`, default `false`)

| Before (still the default) | With `--fullSigs=true` |
|---|---|
| Signature written as 1,332 hex characters | Written as `#<len>:` + raw bytes: 666 B Falcon, 64 B ECDSA. The deserialiser reads length-prefixed binary, and still reads the old hex text unchanged |
| Kafka padding carries `KAFKA_PRE_VALIDATED` (unsigned) | Kafka padding is signed with the scheme under test (signed data `txId|payload`, so repeated payload strings still get distinct signatures). Signing energy is not charged to the primary, because the producer signs upstream, and the CSV energy formula already counts one signature per transaction |
| Replicas verify only the block signature, but are charged `tx x t_verify` | Replicas verify **every** transaction signature (a bad one makes the block invalid, I(v)) and are charged `(tx signatures present + 1 block signature) x t_verify` |

`--fullSigs` is a flag, not the new default, because the instructions said to keep default behaviour. It changes every block's size (Section 2c), and the other Chapter 4 results were produced without it. If you want it everywhere, the other result sets would need re-running with `--fullSigs=true`.

## 2c. Small blocks unaffected

Rerun at 15 tx, tau = 3 s, seed 1, 300 s, with the new binary and default flags (fragmentation on, `--fullSigs` off). The per-block CSVs are **byte-for-byte identical** (`cmp`) to the round-2 runs:
- `sigcmp/falcon_tx15_s1`
- `sigcmp/ecdsa_tx15_s1`
- `sweep/tx15_s1`

Outputs are in `round3/check15/`. A 15-tx block (22 KB) never reaches the UDP limit, so the fragmentation path is never taken (`fragments_sent=0`).

With `--fullSigs=true` at 15 tx, seed 1, the run commits the same 99 heights on every node. The values differ for the reasons below:

| Metric (mean of rows) | Falcon: default -> fullSigs | ECDSA: default -> fullSigs | Why |
|---|---|---|---|
| Block size | 22,193 -> 11,617 B (-47.7 %) | 2,930 -> 1,970 B (-32.8 %) | Binary instead of hex signatures. All 15 transactions were already gossip-signed (about 300 gossip tx per round), so signing the Kafka padding adds nothing at 15 tx |
| Zstd saving | 48.4 -> 2.6 % | 47.6 -> 18.0 % | The hex redundancy is gone (see COMPRESSION.md) |
| Finality | 24.51 -> 20.49 ms (-16.4 %) | 14.12 -> 13.16 ms (-6.8 %) | Half the bytes on the bus per Pre-Prepare and per gossip transaction. This outweighs the extra block-signature verification (+0.15 / +0.04 ms) |
| TPS (Eq 3.48) | 741.5 -> 749.0 (+1.0 %) | 1,054.5 -> 1,120.4 (+6.2 %) | Follows finality |
| Latency, energy | -0.2 %, 0 % | -0.04 %, 0 % | |

## 2d. Results: Falcon vs ECDSA, 10-500 tx, tau 3 s, 300 s, seeds 1-10

**Columns.**
- **Thesis** = the printed Table 4.5 (one run each).
- **R2** = the previous re-run, with the old wire format and no fragmentation.
- **R3** = this run (`--fragment=true --fullSigs=true`), mean +/- sd over 10 seeds.
- **Bold %** = R3 against the thesis value, where the change exceeds 2 %.

**Data.**
- Raw runs: `round3/runs/sigcmp/`.
- Tables: `analyze_round3.py`, also saved as `round3/sig_tables.md`.
- Figures: `round3/figures/fig_4_6_signature_overhead.png` and `fig_4_6b_finality.png`.

### Committed blocks, Pre-Prepare size, fragments

| Tx | Falcon blocks R2 / R3 | ECDSA blocks R2 / R3 | Falcon Pre-Prepare KB R3 | Falcon fragments per Pre-Prepare R3 | ECDSA Pre-Prepare KB R3 | ECDSA fragments R3 | Falcon MB sent per round R3 | ECDSA MB per round R3 | incomplete msgs (F / E) | forks |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 8.0 +/- 0.0 | 1 +/- 0 | 1.4 +/- 0.0 | 1 +/- 0 | 0.87 +/- 0.00 | 0.20 +/- 0.00 | 0 / 0 | 0 |
| 15 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 11.6 +/- 0.0 | 1 +/- 0 | 2.0 +/- 0.0 | 1 +/- 0 | 0.94 +/- 0.00 | 0.22 +/- 0.00 | 0 / 0 | 0 |
| 25 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 18.8 +/- 0.0 | 1 +/- 0 | 3.1 +/- 0.0 | 1 +/- 0 | 1.08 +/- 0.00 | 0.24 +/- 0.00 | 0 / 0 | 0 |
| 50 | 2.2 +/- 1.2 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 36.8 +/- 0.0 | 1 +/- 0 | 6.1 +/- 0.0 | 1 +/- 0 | 1.42 +/- 0.00 | 0.29 +/- 0.00 | 0 / 0 | 0 |
| 75 | 1.5 +/- 0.7 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 54.8 +/- 0.0 | 1 +/- 0 | 9.0 +/- 0.0 | 1 +/- 0 | 1.76 +/- 0.00 | 0.35 +/- 0.00 | 0 / 0 | 0 |
| 100 | 1.1 +/- 0.6 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 72.7 +/- 0.0 | 2 +/- 0 | 11.8 +/- 0.0 | 1 +/- 0 | 2.10 +/- 0.00 | 0.40 +/- 0.00 | 0 / 0 | 0 |
| 150 | 0.6 +/- 0.5 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 108.7 +/- 0.0 | 2 +/- 0 | 17.6 +/- 0.0 | 1 +/- 0 | 2.79 +/- 0.00 | 0.51 +/- 0.00 | 0 / 0 | 0 |
| 200 | 0.5 +/- 0.5 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 144.7 +/- 0.0 | 3 +/- 0 | 23.5 +/- 0.0 | 1 +/- 0 | 3.47 +/- 0.00 | 0.62 +/- 0.00 | 0 / 0 | 0 |
| 250 | 0.5 +/- 0.5 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 180.6 +/- 0.0 | 3 +/- 0 | 29.3 +/- 0.0 | 1 +/- 0 | 4.15 +/- 0.00 | 0.73 +/- 0.00 | 0 / 0 | 0 |
| 500 | 0.0 +/- 0.0 / 99.0 +/- 0.0 | 99.0 +/- 0.0 / 99.0 +/- 0.0 | 360.4 +/- 0.0 | 6 +/- 0 | 58.3 +/- 0.0 | 1 +/- 0 | 7.57 +/- 0.00 | 1.29 +/- 0.00 | 0 / 0 | 0 |

### TPS (Eq 3.48, mean of rows)

| Tx | Falcon thesis / R2 / R3 | ECDSA thesis / R2 / R3 | dTPS % (Falcon vs ECDSA) thesis / R2 / R3 |
|---|---|---|---|
| 10 | 1034 / 538 +/- 4 / 691 +/- 19 **-33.2%** | 1131 / 753 +/- 10 / 755 +/- 8 **-33.3%** | -8.5 / -28.6 +/- 0.8 / -8.5 +/- 2.6 |
| 15 | 797 / 743 +/- 1 / 753 +/- 5 **-5.5%** | 1149 / 1056 +/- 11 / 1109 +/- 9 **-3.5%** | -30.6 / -29.7 +/- 0.7 / -32.1 +/- 0.8 |
| 25 | 1077 / 1054 +/- 3 / 1034 +/- 2 **-4.0%** | 1755 / 1651 +/- 22 / 1693 +/- 15 **-3.5%** | -38.6 / -36.2 +/- 0.9 / -38.9 +/- 0.5 |
| 50 | 3769 / BLOCKED / 1508 +/- 3 **-60.0%** | 4049 / 3359 +/- 76 / 2829 +/- 31 **-30.1%** | -6.9 / BLOCKED / -46.7 +/- 0.6 |
| 75 | 1890 / BLOCKED / 1755 +/- 1 **-7.1%** | 4719 / 3504 +/- 13 / 4238 +/- 76 **-10.2%** | -60.0 / BLOCKED / -58.6 +/- 0.7 |
| 100 | 7231 / BLOCKED / 1634 +/- 12 **-77.4%** | 11617 / 4102 +/- 11 / 4171 +/- 11 **-64.1%** | -37.8 / BLOCKED / -60.8 +/- 0.3 |
| 150 | 2309 / BLOCKED / 1806 +/- 14 **-21.8%** | 5508 / 5129 +/- 9 / 5121 +/- 10 **-7.0%** | -58.1 / BLOCKED / -64.7 +/- 0.3 |
| 200 | 2457 / BLOCKED / 1880 +/- 13 **-23.5%** | 6187 / 5834 +/- 8 / 5869 +/- 8 **-5.1%** | -60.3 / BLOCKED / -68.0 +/- 0.2 |
| 250 | 29536 / BLOCKED / 1946 +/- 13 **-93.4%** | 29243 / 6398 +/- 7 / 6422 +/- 7 **-78.0%** | 1.0 / BLOCKED / -69.7 +/- 0.2 |
| 500 | 70684 / BLOCKED / 2118 +/- 7 **-97.0%** | 55580 / 7948 +/- 5 / 8012 +/- 2 **-85.6%** | 27.2 / BLOCKED / -73.6 +/- 0.1 |

### Latency and finality (ms)

| Tx | Falcon latency thesis / R2 / R3 | ECDSA latency thesis / R2 / R3 | Falcon finality thesis / R2 / R3 | ECDSA finality thesis / R2 / R3 | Falcon finality from t3, R3 | ECDSA finality from t3, R3 |
|---|---|---|---|---|---|---|
| 10 | 2741 / 2747 +/- 6 / 2742 +/- 6 | 2733 / 2736 +/- 5 / 2736 +/- 5 | 15.68 / 22.06 +/- 0.08 / 17.27 +/- 0.11 **+10.1%** | 10.89 / 13.24 +/- 0.06 / 13.03 +/- 0.07 **+19.6%** | 26.58 +/- 0.10 | 14.96 +/- 0.03 |
| 15 | 2622 / 2625 +/- 8 / 2621 +/- 8 | 2609 / 2612 +/- 7 / 2612 +/- 7 | 19.62 / 24.48 +/- 0.04 / 20.41 +/- 0.08 **+4.0%** | 12.8 / 14.03 +/- 0.08 / 13.22 +/- 0.06 **+3.2%** | 33.51 +/- 0.08 | 16.14 +/- 0.05 |
| 25 | 2377 / 2383 +/- 9 / 2378 +/- 9 | 2359 / 2365 +/- 9 / 2364 +/- 9 | 24.22 / 28.84 +/- 0.05 / 24.61 +/- 0.07 | 13.6 / 15.07 +/- 0.05 / 14.15 +/- 0.06 **+4.0%** | 47.96 +/- 0.16 | 18.16 +/- 0.05 |
| 50 | 1757 / BLOCKED / 1766 +/- 11 | 1740 / 1744 +/- 11 / 1743 +/- 11 | 27.73 / BLOCKED / 31.90 +/- 0.06 **+15.0%** | 15.05 / 17.74 +/- 0.09 / 16.37 +/- 0.08 **+8.8%** | 82.60 +/- 0.12 | 23.20 +/- 0.05 |
| 75 | 1241 / BLOCKED / 1246 +/- 11 | 1211 / 1217 +/- 11 / 1214 +/- 11 | 35.97 / BLOCKED / 38.05 +/- 0.04 **+5.8%** | 16.81 / 20.97 +/- 0.05 / 17.93 +/- 0.10 **+6.6%** | 118.70 +/- 0.10 | 28.09 +/- 0.07 |
| 100 | 935 / BLOCKED / 981 +/- 8 | 912 / 922 +/- 8 / 921 +/- 8 | 32.41 / BLOCKED / 66.47 +/- 0.48 **+105.1%** | 16.93 / 23.02 +/- 0.06 / 22.00 +/- 0.06 **+29.9%** | 138.17 +/- 0.46 | 35.45 +/- 0.11 |
| 150 | 673 / BLOCKED / 716 +/- 5 | 626 / 629 +/- 5 / 629 +/- 5 | 47.92 / BLOCKED / 90.07 +/- 0.64 **+88.0%** | 23.78 / 25.88 +/- 0.05 / 26.13 +/- 0.06 **+9.9%** | 196.37 +/- 0.61 | 47.50 +/- 0.15 |
| 200 | 542 / BLOCKED / 602 +/- 4 | 484 / 486 +/- 4 / 487 +/- 4 | 55.77 / BLOCKED / 114.89 +/- 0.81 **+106.0%** | 27.31 / 28.94 +/- 0.04 / 29.51 +/- 0.04 **+8.1%** | 256.47 +/- 0.80 | 59.38 +/- 0.09 |
| 250 | 383 / BLOCKED / 546 +/- 3 | 377 / 402 +/- 3 / 403 +/- 3 | 26.05 / BLOCKED / 138.19 +/- 1.19 **+430.5%** | 20.13 / 31.60 +/- 0.04 / 32.84 +/- 0.04 **+63.2%** | 314.35 +/- 1.16 | 71.27 +/- 0.12 |
| 500 | 171 / BLOCKED / 533 +/- 2 | 202 / 248 +/- 2 / 250 +/- 2 | 26.7 / BLOCKED / 254.34 +/- 1.11 **+852.6%** | 23.13 / 44.31 +/- 0.03 / 46.29 +/- 0.02 **+100.1%** | 605.53 +/- 1.09 | 130.49 +/- 0.03 |

### Summary values

Measurable sizes (both schemes commit): [10, 15, 25, 50, 75, 100, 150, 200, 250, 500].

| Quantity | Thesis | Round 3 mean +/- sd |
|---|---|---|
| Falcon TPS below ECDSA, mean over sizes <= 200 tx, -(TPS_F - TPS_E) / TPS_E (thesis: "ECDSA advantage") | 37.6 % | 47.3 +/- 0.4 % |
| Falcon vs ECDSA TPS at 250 tx (TPS_F - TPS_E) / TPS_E | +1.0 % | -69.7 +/- 0.2 % |
| Falcon vs ECDSA TPS at 500 tx (TPS_F - TPS_E) / TPS_E | +27.2 % | -73.6 +/- 0.1 % |
| Falcon finality above ECDSA, mean over sizes (receipt-anchored, as logged) | 71.5 % | 187.4 +/- 0.6 % |
| Falcon finality above ECDSA, mean over sizes (anchored at t3) | - | 256.8 +/- 0.3 % |

Sizes where Falcon mean TPS exceeds ECDSA (round 3): none.
- 10 tx: Falcon > ECDSA in 0 of 10 seeds
- 15 tx: Falcon > ECDSA in 0 of 10 seeds
- 25 tx: Falcon > ECDSA in 0 of 10 seeds
- 50 tx: Falcon > ECDSA in 0 of 10 seeds
- 75 tx: Falcon > ECDSA in 0 of 10 seeds
- 100 tx: Falcon > ECDSA in 0 of 10 seeds
- 150 tx: Falcon > ECDSA in 0 of 10 seeds
- 200 tx: Falcon > ECDSA in 0 of 10 seeds
- 250 tx: Falcon > ECDSA in 0 of 10 seeds
- 500 tx: Falcon > ECDSA in 0 of 10 seeds

## Reading the results

1. **Falcon blocks above 45 tx are now measurable.**
   - At 50 and 75 tx the Falcon Pre-Prepare is only 37 and 55 KB with binary signatures, so it fits in one datagram. Round 2 blocked these sizes only because of the hex encoding.
   - From 100 tx the Pre-Prepare needs 2 to 6 fragments per copy. All of them arrive: 0 incomplete messages in 100 Falcon runs.
2. **No crossover.** Falcon's TPS shortfall grows from 8.5 % (10 tx) to 73.6 % (500 tx), and Falcon is behind in every seed at every size. The averaged shortfall over sizes <= 200 tx is 47.3 % (thesis 37.6 %).
3. **Where the thesis's Falcon numbers at 250 and 500 tx came from.** The +1.0 % and +27.2 % came from runs that delivered almost no blocks. `csv/falcon_actual.csv` holds only 254 rows at 500 tx, against about 1,974 for the other sizes. Per-block TPS from a handful of rows with tiny receipt-anchored finality gives the 70,684 TPS printed. Those values measured the UDP failure, not Falcon.
4. **Finality.** Logged (receipt-anchored) finality understates Falcon's cost at large sizes. The last replica to receive a 360 KB Pre-Prepare starts its clock up to about 0.7 s after the primary (19 copies x 360 KB at 80 Mbit/s).
   - Anchored at t3, Falcon finality at 500 tx is 605.5 ms against ECDSA's 130.5 ms.
   - Averaged over all sizes, Falcon is 187.4 % above ECDSA as logged (thesis 71.5 %), and 256.8 % above anchored at t3.
5. **The ECDSA column also moved** against both the thesis and R2, by -3.5 % to -86 % in TPS:
   - At 250 and 500 tx the thesis's ECDSA values (29,243 and 55,580 TPS) were already not reproduced in round 2 (6,398 and 7,948).
   - The R2-to-R3 changes come from the wire format (smaller ECDSA blocks and gossip, so different timing) and the extra block-signature verification.
   - The mean-of-rows TPS is sensitive to the few rows with very small finality (THESIS_NUMBERS.md, finding C), which is why ECDSA 75 tx sits above 100 tx.
6. **Latency** is still dominated by the Kafka queue wait. Falcon's is 60 to 283 ms higher from 100 tx upwards (6 to 32 ms at 10-75 tx), which is the extra finality.

## Text that changes

- **Abstract, 4.2.5 and Table 4.6.**
  - Replace "Falcon exceeds ECDSA by 27.2 % at 500 tx" and the parity at 250 tx with: Falcon-512's per-block TPS is 8.5 % (10 tx) to 73.6 % (500 tx) below ECDSA's, the gap widening with block size, because a Falcon block is about 6.2 times larger on the wire.
  - Replace the 37.6 % average with 47.3 % (sizes <= 200 tx).
  - Replace the 71.5 % finality overhead with 187 % (as logged) or 257 % (from the proposal time).
- **Method (Chapter 3).** Say that consensus messages above the 65,507-byte UDP limit are fragmented at application level and paced at 80 Mbit/s, that every transaction carries a binary signature, and that replicas verify all of them.
