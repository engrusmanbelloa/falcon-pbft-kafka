# Thesis numbers, round 4: full signatures and both finality anchors

**What was run:**
- Every Chapter 4 result set, re-run with `--fullSigs=true`: every transaction, Kafka padding included, carries a binary Falcon-512 (666 B) or ECDSA (64 B) signature, and replicas verify all of them.
- Fragmentation was on: messages above 65,507 B are paced at 80 Mbit/s.
- Seeds 1-10; 540 runs, all of which exited cleanly.
- Configurations are as in `run_thesis.sh` (see `../THESIS_NUMBERS.md`, "Sources").

**How to read the tables:**
- **Current thesis value** is the value in the Google Doc as read today. Topology, Byzantine and quantum-attack values were already updated to the round-2 ten-seed means; Tables 4.1-4.5 and the compression sections still hold the original values.
- **New** is the mean +/- sample sd over 10 seeds. Values are computed as `plot-results.py` does: the mean over all rows of all 20 nodes, per run.
- **CHANGED** marks a move of more than 2 %. A percentage change against a value close to zero (for example -0.01 % or +1.0 %) is not meaningful; read the new value directly.
- **Two finality anchors**, in every table that involves finality, TPS or latency:
  - **R (receipt-anchored)**: finality starts when *this node* receives the Pre-Prepare. This is what the simulator has always logged.
  - **P (proposal-anchored)**: finality starts at the *primary's proposal time* t3. This is the thesis's own definition (Section 3.6.2 / Eq 3.49: "from when a block is first proposed until it becomes the canonical committed block", Habib et al., 2025).
  - P-TPS is Eq 3.48 with that finality: tx / (finality_P + tx x t_sign).
  - P-latency is the Kafka wait plus finality_P, i.e. exactly t4 - t1.
  - The simulator now writes all three as extra CSV columns (`--propCols=true`). t3 is the primary's exact proposal time.
  - For the primary's own row R = P. For every other row P >= R; the difference is the time the Pre-Prepare spends on the wire.

## Headline changes

| Quantity (where in thesis) | Current thesis | R, receipt-anchored | P, proposal-anchored (thesis definition) |
|---|---|---|---|
| Average TPS, Table 4.1 (Abstract, 4.2.1, 5.2) | 654.28 | 610.44 +/- 2.25 (-6.7 %) | **340.16 +/- 0.50 (-48.0 %)** |
| Average improvement over PQ-DPoL, mean of rows | 463.2 % | 426.8 +/- 2.0 % | **200.7 +/- 0.4 %** |
| Improvement from column averages | 483.9 % | 444.8 +/- 2.0 % | 203.6 +/- 0.4 % |
| Maximum improvement | 686.9 % at 13 tx | 567.7 % at 13 tx | 221.8 % at 19 tx |
| Average latency, Table 4.2 | 2,719.21 ms | 2,718.47 +/- 5.95 (0.0 %) | 2,728.63 +/- 5.97 (+0.3 %) |
| Energy, Table 4.3 | 34-114 uWh, avg 74 | unchanged (formula) | unchanged |
| Finality at 20 validators, Table 4.4 | 24.20 ms | 20.38 +/- 0.07 | **33.46 +/- 0.12** |
| Finality at 5 / 50 validators | 5.11 / 89.98 ms | 3.88 / 83.10 | **5.96 / 135.58** |
| Faster than PoTE at 5 validators | 89.8 % | 92.2 % | 88.1 % |
| PoTE at 50 validators | parity (0.0 %) | 7.7 % faster | **50.6 % slower**; crossover about 32 validators (linear interpolation) |
| Growth from 5 to 50 validators | 17.6-fold, n^1.25 | 21.4-fold, n^1.33 | 22.8-fold, n^1.36 |
| Finality range at 20 validators | 9.48-55.57 ms | 5.51-36.14 | 29.32-36.89 |
| Topology finality, star / mesh / ring (4.1.1) | 20.7 / 24.4 / 32.1 ms | 16.71 / 20.39 / 32.09 | 29.88 / 33.47 / 47.36 |
| Mesh-star gap | 3.7 ms | 3.68 | 3.59 |
| Falcon TPS below ECDSA, sizes <= 200 tx (Table 4.6) | 37.6 % | 47.3 +/- 0.4 % | 67.4 +/- 0.0 % |
| Falcon vs ECDSA at 250 / 500 tx | +1.0 % / +27.2 % | -69.7 / -73.6 % | -77.0 / -77.9 % |
| Falcon finality above ECDSA, mean over sizes | 71.5 % | 187.4 % | 257.1 % |
| Byzantine: success ratio / rounds lost / with eligibility | 94.6 % / 10.7 / 96.6 % | identical (94.62 / 10.7 / 96.63): the round outcomes do not depend on signature encoding | same |
| Byzantine and fault-free mean TPS | 744.4 / 744.2 | 752.7 / 753.0 (+1.1 %) | 412.0 / 411.7 (-44.7 %) |
| Byzantine and fault-free mean finality | 24.40 / 24.41 ms | 20.40 / 20.41 | 33.47 / 33.49 |
| Quantum attack, committed tx/s (4.3.2, Table 4.6) | 4.61 before, 4.70 Falcon after | 4.61 / 4.70 (unchanged) | same |
| Quantum attack, per-block TPS | Falcon 745.9 after, ECDSA 1,054.4 before | 748.9 / 1,111.4 | 411.2 / 898.0 |
| Forks, all experiments | 0 | 0 | 0 |

## Is the 3-19 tx TPS series monotonic?

**Receipt-anchored: no.** Every seed drops 7-18 % from 13 to 14 tx; the mean goes from 824.2 to 723.6. Two seeds also drop at 13 tx: seed 8 by 8.2 % and seed 10 by 0.9 %.

**Proposal-anchored: no, but almost.** The only drop is 0.1-0.8 % from 15 to 16 tx, in every seed (mean 411.4 -> 409.7); one seed also dips 0.15 % at 18 tx. Otherwise TPS rises at every step, from 161.1 to 438.5. That 0.1-0.8 % is within a few run-to-run standard deviations.

Receipt anchoring produces the large, irregular steps. Its per-row TPS includes rows from nodes that received the Pre-Prepare late and so record a very small finality (finding C in `../THESIS_NUMBERS.md`). The current sentence in 4.2.1, "TPS is not strictly monotonic in block size, because it is averaged over every node's record of each block", is accurate for R. Under P the series is effectively monotonic.

## Text claims that change

1. **Section 4.2.4, Table 4.4.** Under the thesis's own finality definition (proposal-anchored):
   - the model is faster than PoTE only below about 32 validators;
   - at 50 validators it is 50.6 % slower (135.6 against 90 ms), not at parity;
   - the scaling is about n^1.36, and 20-validator finality is 33.5 ms;
   - the "Average (5 and 50 nodes)" row becomes 70.8 against 70 ms, i.e. -1.1 %.

   Under receipt anchoring the numbers improve slightly on the current text, but that anchor is not what Eq 3.49 defines.
2. **TPS (Abstract, 4.2.1, 5.2, 5.3).** With full signatures:
   - average TPS is 610 (R) or 340 (P), not 654;
   - the improvement over PQ-DPoL is 427 % (R) or 201 % (P), not 463 %.
3. **Section 4.2.5, Table 4.6.** There is still no crossover. Falcon is below ECDSA at every size in both anchors: by 8.5-73.6 % (R) or 46-78 % (P).
4. **Latency vs load (tau = 0.5 s; not a numbered table).** With full signatures, Falcon blocks of 500 and 1,000 tx (360 and 720 KB) cannot reach 19 peers within a 0.5 s round at 80 Mbit/s (19 x 360 KB = 0.68 s). Fragments are lost, nodes fall behind with no catch-up, and the runs commit 0 of 117 rounds. Up to 250 tx all 117 rounds commit.
5. **Byzantine and quantum attack.** Round outcomes and committed throughput are identical to the current text. Only TPS and finality move, and those depend on the anchor.
6. **Compression (4.2.6-4.2.8).** See `COMPRESSION.md`. Measured Zstd on full-signature Falcon blocks saves 2.4-3.8 % at 10-100 kB and 3.0-3.5 % at 10k-100k transactions. The simulator's own measurement on the 3-19 tx blocks is -0.3 to 2.8 %.
   - **PQ-DPoL's Fig 2 axis is transactions, not bytes.** The published figure reads "Data Size (Transactions)".

## Figures

- `figures/receipt_anchored/` and `figures/proposal_anchored/` each hold the full Chapter 4 set, drawn from the corresponding pooled data.
- **Fig 4.7** is replaced by `fig_4_7_compression_vs_bytes.png`. The left panel is measured saving against block size in bytes, including the 3-19 tx sweep blocks. The right panel is against transactions, with PQ-DPoL's reported points and the Eq 3.56 curve.
- **Figs 4.8 and 4.9** are still drawn from the Eq 3.56 model (unchanged code). `COMPRESSION.md` gives the measured values that should replace them.
- **Fig 4.4** is in uWh.

## Tables (R = receipt-anchored, P = proposal-anchored; one value where both are equal)


### Section 4.1.1 / Figure 4.1: Topology (15 tx, tau = 3 s, 300 s, fault-free)

Current thesis values: Section 4.1.1 text (already updated to the round-2 ten-seed means). The text quotes no topology TPS.

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| star mean finality (ms) | 20.7 | R: 16.71 +/- 0.00<br>P: 29.88 +/- 0.01 | R: **CHANGED -19.3%**<br>P: **CHANGED +44.3%** |
| star mean TPS (all rows) | - | R: 859.5 +/- 0.1<br>P: 465.6 +/- 0.1 |  |
| star committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh mean finality (ms) | 24.4 | R: 20.39 +/- 0.05<br>P: 33.47 +/- 0.08 | R: **CHANGED -16.4%**<br>P: **CHANGED +37.2%** |
| mesh mean TPS (all rows) | - | R: 754.8 +/- 6.4<br>P: 411.9 +/- 0.9 |  |
| mesh committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| ring mean finality (ms) | 32.1 | R: 32.09 +/- 0.00<br>P: 47.36 +/- 0.00 | R: -0.0%<br>P: **CHANGED +47.5%** |
| ring mean TPS (all rows) | - | R: 441.3 +/- 0.0<br>P: 298.1 +/- 0.0 |  |
| ring committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh - star finality gap (ms) | 3.7 | R: 3.68 +/- 0.05<br>P: 3.59 +/- 0.08 | R: -0.5%<br>P: **CHANGED -3.0%** |

### Table 4.1 / Figure 4.2: TPS vs PQ-DPoL (3-19 tx, tau = 3 s, 300 s, fault-free)

PQ-DPoL values are published (Kim et al., 2024) and fixed. Improvement % = (ours - PQ-DPoL) / PQ-DPoL.

| Tx | Thesis TPS | New TPS mean +/- sd | Change | Thesis improvement % | New improvement % | Committed blocks (of 99) |
|---|---|---|---|---|---|---|
| 3 | 220.19 | R: 213.15 +/- 2.60<br>P: 161.10 +/- 0.31 | R: **CHANGED -3.2%**<br>P: **CHANGED -26.8%** | 250.3 | R: 239.1 +/- 4.1<br>P: 156.3 +/- 0.5 | 99.0 +/- 0.0 |
| 4 | 288.16 | R: 270.38 +/- 2.82<br>P: 200.34 +/- 0.35 | R: **CHANGED -6.2%**<br>P: **CHANGED -30.5%** | 289.8 | R: 265.7 +/- 3.8<br>P: 171.0 +/- 0.5 | 99.0 +/- 0.0 |
| 5 | 342.47 | R: 335.70 +/- 4.68<br>P: 233.53 +/- 0.48 | R: -2.0%<br>P: **CHANGED -31.8%** | 306.8 | R: 298.8 +/- 5.6<br>P: 177.4 +/- 0.6 | 99.0 +/- 0.0 |
| 6 | 414.94 | R: 391.88 +/- 6.22<br>P: 260.90 +/- 0.45 | R: **CHANGED -5.6%**<br>P: **CHANGED -37.1%** | 365.8 | R: 339.9 +/- 7.0<br>P: 192.9 +/- 0.5 | 99.0 +/- 0.0 |
| 7 | 462.81 | R: 419.46 +/- 5.13<br>P: 289.03 +/- 0.51 | R: **CHANGED -9.4%**<br>P: **CHANGED -37.5%** | 392.1 | R: 346.0 +/- 5.5<br>P: 207.3 +/- 0.5 | 99.0 +/- 0.0 |
| 8 | 479.48 | R: 467.47 +/- 5.21<br>P: 309.99 +/- 0.82 | R: **CHANGED -2.5%**<br>P: **CHANGED -35.3%** | 351.8 | R: 340.5 +/- 4.9<br>P: 192.1 +/- 0.8 | 99.0 +/- 0.0 |
| 9 | 530.68 | R: 503.23 +/- 6.06<br>P: 331.82 +/- 0.76 | R: **CHANGED -5.2%**<br>P: **CHANGED -37.5%** | 378.5 | R: 353.8 +/- 5.5<br>P: 199.2 +/- 0.7 | 99.0 +/- 0.0 |
| 10 | 592.36 | R: 690.92 +/- 19.27<br>P: 350.78 +/- 1.10 | R: **CHANGED +16.6%**<br>P: **CHANGED -40.8%** | 433.1 | R: 521.8 +/- 17.3<br>P: 215.7 +/- 1.0 | 99.0 +/- 0.0 |
| 11 | 819.02 | R: 734.53 +/- 15.84<br>P: 368.73 +/- 0.80 | R: **CHANGED -10.3%**<br>P: **CHANGED -55.0%** | 608.8 | R: 535.7 +/- 13.7<br>P: 219.1 +/- 0.7 | 99.0 +/- 0.0 |
| 12 | 856.33 | R: 802.58 +/- 27.69<br>P: 377.90 +/- 1.37 | R: **CHANGED -6.3%**<br>P: **CHANGED -55.9%** | 579.3 | R: 536.7 +/- 22.0<br>P: 199.8 +/- 1.1 | 99.0 +/- 0.0 |
| 13 | 971.27 | R: 824.16 +/- 29.72<br>P: 393.43 +/- 0.88 | R: **CHANGED -15.1%**<br>P: **CHANGED -59.5%** | 686.9 | R: 567.7 +/- 24.1<br>P: 218.7 +/- 0.7 | 99.0 +/- 0.0 |
| 14 | 907.59 | R: 723.57 +/- 3.89<br>P: 397.61 +/- 0.75 | R: **CHANGED -20.3%**<br>P: **CHANGED -56.2%** | 621.2 | R: 474.9 +/- 3.1<br>P: 215.9 +/- 0.6 | 99.0 +/- 0.0 |
| 15 | 796.59 | R: 752.80 +/- 5.26<br>P: 411.39 +/- 0.75 | R: **CHANGED -5.5%**<br>P: **CHANGED -48.4%** | 471.5 | R: 440.1 +/- 3.8<br>P: 195.1 +/- 0.5 | 99.0 +/- 0.0 |
| 16 | 833.23 | R: 762.72 +/- 2.40<br>P: 409.74 +/- 0.99 | R: **CHANGED -8.5%**<br>P: **CHANGED -50.8%** | 522.4 | R: 469.7 +/- 1.8<br>P: 206.1 +/- 0.7 | 99.0 +/- 0.0 |
| 17 | 832.06 | R: 796.60 +/- 1.53<br>P: 423.12 +/- 0.94 | R: **CHANGED -4.3%**<br>P: **CHANGED -49.1%** | 513.4 | R: 487.2 +/- 1.1<br>P: 211.9 +/- 0.7 | 99.0 +/- 0.0 |
| 18 | 869.59 | R: 827.89 +/- 3.94<br>P: 424.87 +/- 1.26 | R: **CHANGED -4.8%**<br>P: **CHANGED -51.1%** | 537.7 | R: 507.1 +/- 2.9<br>P: 211.6 +/- 0.9 | 99.0 +/- 0.0 |
| 19 | 906.04 | R: 860.38 +/- 2.31<br>P: 438.51 +/- 0.81 | R: **CHANGED -5.0%**<br>P: **CHANGED -51.6%** | 564.9 | R: 531.4 +/- 1.7<br>P: 221.8 +/- 0.6 | 99.0 +/- 0.0 |

### Table 4.1 averages (quoted in Abstract, 4.2.1, 5.2, 5.3)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Average TPS, Falcon-PBFT-Kafka | 654.28 | R: 610.44 +/- 2.25<br>P: 340.16 +/- 0.50 | R: **CHANGED -6.7%**<br>P: **CHANGED -48.0%** |
| Average TPS, PQ-DPoL (published) | 112.04 | 112.04 +/- 0.00 | -0.0% |
| Average improvement, mean of per-row % (463.2%) | 463.2 | R: 426.8 +/- 2.0<br>P: 200.7 +/- 0.4 | R: **CHANGED -7.9%**<br>P: **CHANGED -56.7%** |
| Improvement from column averages (483.9%) | 483.9 | R: 444.8 +/- 2.0<br>P: 203.6 +/- 0.4 | R: **CHANGED -8.1%**<br>P: **CHANGED -57.9%** |
| Improvement at 3 tx (250.3%) | 250.3 | R: 239.1 +/- 4.1<br>P: 156.3 +/- 0.5 | R: **CHANGED -4.5%**<br>P: **CHANGED -37.6%** |
| TPS at 3 tx (220.19) | 220.19 | R: 213.15 +/- 2.60<br>P: 161.10 +/- 0.31 | R: **CHANGED -3.2%**<br>P: **CHANGED -26.8%** |
| TPS at 19 tx (906.04) | 906.04 | R: 860.38 +/- 2.31<br>P: 438.51 +/- 0.81 | R: **CHANGED -5.0%**<br>P: **CHANGED -51.6%** |
| Maximum per-row improvement (old: 686.9% at 13 tx) | 686.9 at 13 | R: 567.7 at 13 tx<br>P: 221.8 at 19 tx | **CHANGED** |

**Is the 3-19 tx TPS series monotonic (receipt-anchored)?** No: mean TPS falls at 14 tx (824.2 -> 723.6). Per seed: seed 1: not, seed 2: not, seed 3: not, seed 4: not, seed 5: not, seed 6: not, seed 7: not, seed 8: not, seed 9: not, seed 10: not.

**Is the 3-19 tx TPS series monotonic (proposal-anchored)?** No: mean TPS falls at 16 tx (411.4 -> 409.7). Per seed: seed 1: not, seed 2: not, seed 3: not, seed 4: not, seed 5: not, seed 6: not, seed 7: not, seed 8: not, seed 9: not, seed 10: not.


### Table 4.2 / Figure 4.3: Transaction latency (3-19 tx)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| latency at 3 tx (ms) | 2911.28 | R: 2913.14 +/- 4.73<br>P: 2917.08 +/- 4.74 | R: +0.1%<br>P: +0.2% |
| latency at 4 tx (ms) | 2888.96 | R: 2889.43 +/- 4.28<br>P: 2893.94 +/- 4.29 | R: +0.0%<br>P: +0.2% |
| latency at 5 tx (ms) | 2865.21 | R: 2864.49 +/- 4.35<br>P: 2869.93 +/- 4.36 | R: -0.0%<br>P: +0.2% |
| latency at 6 tx (ms) | 2840.55 | R: 2839.85 +/- 4.59<br>P: 2846.22 +/- 4.60 | R: -0.0%<br>P: +0.2% |
| latency at 7 tx (ms) | 2818.85 | R: 2815.51 +/- 4.54<br>P: 2821.94 +/- 4.55 | R: -0.1%<br>P: +0.1% |
| latency at 8 tx (ms) | 2795.01 | R: 2791.67 +/- 4.86<br>P: 2798.91 +/- 4.87 | R: -0.1%<br>P: +0.1% |
| latency at 9 tx (ms) | 2769.49 | R: 2767.18 +/- 5.30<br>P: 2774.93 +/- 5.31 | R: -0.1%<br>P: +0.2% |
| latency at 10 tx (ms) | 2744.59 | R: 2741.77 +/- 5.55<br>P: 2751.08 +/- 5.60 | R: -0.1%<br>P: +0.2% |
| latency at 11 tx (ms) | 2719.00 | R: 2717.48 +/- 5.89<br>P: 2727.49 +/- 5.95 | R: -0.1%<br>P: +0.3% |
| latency at 12 tx (ms) | 2694.00 | R: 2693.01 +/- 6.39<br>P: 2704.31 +/- 6.37 | R: -0.0%<br>P: +0.4% |
| latency at 13 tx (ms) | 2669.80 | R: 2669.34 +/- 6.64<br>P: 2681.09 +/- 6.62 | R: -0.0%<br>P: +0.4% |
| latency at 14 tx (ms) | 2645.31 | R: 2645.40 +/- 7.07<br>P: 2657.98 +/- 7.05 | R: +0.0%<br>P: +0.5% |
| latency at 15 tx (ms) | 2621.46 | R: 2621.04 +/- 7.58<br>P: 2634.15 +/- 7.55 | R: -0.0%<br>P: +0.5% |
| latency at 16 tx (ms) | 2597.01 | R: 2597.36 +/- 8.06<br>P: 2611.81 +/- 8.07 | R: +0.0%<br>P: +0.6% |
| latency at 17 tx (ms) | 2573.08 | R: 2572.92 +/- 8.44<br>P: 2587.96 +/- 8.50 | R: -0.0%<br>P: +0.6% |
| latency at 18 tx (ms) | 2548.81 | R: 2549.42 +/- 8.69<br>P: 2565.88 +/- 8.73 | R: +0.0%<br>P: +0.7% |
| latency at 19 tx (ms) | 2524.18 | R: 2524.99 +/- 8.88<br>P: 2541.93 +/- 8.91 | R: +0.0%<br>P: +0.7% |
| Average latency (ms) | 2719.21 | R: 2718.47 +/- 5.95<br>P: 2728.63 +/- 5.97 | R: -0.0%<br>P: +0.3% |

### Table 4.3 / Figure 4.4: Energy per block (Eq. 3.57; deterministic)

Energy is computed by formula (5 uWh x Ntx + 1 uWh x 19 peers); the re-run only confirms the CSV matches.

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| energy per block at 3 tx (uWh) | 34 | 34.00 +/- 0.00 | +0.0% |
| energy per block at 10 tx (uWh) | 69 | 69.00 +/- 0.00 | +0.0% |
| energy per block at 15 tx (uWh) | 94 | 94.00 +/- 0.00 | +0.0% |
| energy per block at 19 tx (uWh) | 114 | 114.00 +/- 0.00 | +0.0% |
| Average energy per block (uWh) | 74.00 | 74.00 +/- 0.00 | +0.0% |

### Table 4.4 / Figure 4.5: Finality vs validators (15 tx, tau = 2.0 s, 60 s, fault-free)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| finality, 5 validators (ms) | 5.11 | R: 3.88 +/- 0.02<br>P: 5.96 +/- 0.02 | R: **CHANGED -24.0%**<br>P: **CHANGED +16.6%** |
| committed blocks, 5 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 10 validators (ms) | 11.59 | R: 7.82 +/- 0.06<br>P: 12.65 +/- 0.07 | R: **CHANGED -32.5%**<br>P: **CHANGED +9.1%** |
| committed blocks, 10 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 20 validators (ms) | 24.20 | R: 20.38 +/- 0.07<br>P: 33.46 +/- 0.12 | R: **CHANGED -15.8%**<br>P: **CHANGED +38.2%** |
| committed blocks, 20 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 50 validators (ms) | 89.98 | R: 83.10 +/- 0.17<br>P: 135.58 +/- 0.17 | R: **CHANGED -7.6%**<br>P: **CHANGED +50.7%** |
| committed blocks, 50 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| Improvement vs PoTE at 5 validators, (50 - x)/50 (%) | 89.8 | R: 92.2 +/- 0.0<br>P: 88.1 +/- 0.0 | R: **CHANGED +2.7%**<br>P: -1.9% |
| Improvement vs PoTE at 50 validators, (90 - x)/90 (%) | 0.0 | R: 7.7 +/- 0.2<br>P: -50.6 +/- 0.2 | **CHANGED** |
| Table 'Average' = mean of 5 and 50 validators (ms) | 47.55 | R: 43.49 +/- 0.09<br>P: 70.77 +/- 0.08 | R: **CHANGED -8.5%**<br>P: **CHANGED +48.8%** |
| Improvement vs PoTE average 70 ms, same two points (%) | 32.1 | R: 37.9 +/- 0.1<br>P: -1.1 +/- 0.1 | R: **CHANGED +18.0%**<br>P: **CHANGED -103.4%** |
| For reference: mean of all four finality values (ms) (thesis values give 32.72) | 32.72 | R: 28.80 +/- 0.05<br>P: 46.91 +/- 0.04 | R: **CHANGED -12.0%**<br>P: **CHANGED +43.4%** |
| Finality growth 5 -> 50 validators (x-fold) | 17.6 | R: 21.40 +/- 0.11<br>P: 22.76 +/- 0.09 | R: **CHANGED +21.6%**<br>P: **CHANGED +29.3%** |
| Scaling exponent b in finality ~ n^b, log(f50/f5)/log(10) | 1.25 | R: 1.330 +/- 0.002<br>P: 1.357 +/- 0.002 | R: **CHANGED +6.4%**<br>P: **CHANGED +8.6%** |
| Finality range at 20 validators: minimum row (ms) | 9.48 | R: 5.51 +/- 1.95<br>P: 29.32 +/- 0.65 | R: **CHANGED -41.9%**<br>P: **CHANGED +209.3%** |
| Finality range at 20 validators: maximum row (ms) | 55.57 | R: 36.14 +/- 0.84<br>P: 36.89 +/- 0.42 | R: **CHANGED -35.0%**<br>P: **CHANGED -33.6%** |

### Table 4.5 / Figure 4.6: Falcon-512 vs ECDSA (tau = 3 s, 300 s, fault-free)

Committed blocks are out of 99 rounds run. Full signatures (binary, every tx signed) and application-level fragmentation: Falcon Pre-Prepares above 65,507 B are sent as 2-6 fragments. BLOCKED would mean fewer than half the rounds committed.

| Tx | Falcon blocks | ECDSA blocks | Falcon TPS thesis / new | ECDSA TPS thesis / new | dTPS % thesis / new | Falcon lat ms thesis / new | ECDSA lat ms thesis / new | Falcon fin ms thesis / new | ECDSA fin ms thesis / new |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 1034 / 690.9 +/- 19.3 CHANGED -33.2%<br>P: 1034 / 350.8 +/- 1.1 CHANGED -66.1% | R: 1131 / 754.8 +/- 7.7 CHANGED -33.3%<br>P: 1131 / 655.0 +/- 1.5 CHANGED -42.1% | R: -8.5 / -8.5 +/- 2.6<br>P: -8.5 / -46.4 +/- 0.2 | R: 2741 / 2741.8 +/- 5.6<br>P: 2741 / 2751.1 +/- 5.6 | R: 2733 / 2735.6 +/- 5.4<br>P: 2733 / 2737.4 +/- 5.4 | R: 15.68 / 17.27 +/- 0.11 CHANGED +10.1%<br>P: 15.68 / 26.58 +/- 0.09 CHANGED +69.5% | R: 10.89 / 13.03 +/- 0.07 CHANGED +19.6%<br>P: 10.89 / 14.86 +/- 0.04 CHANGED +36.4% |
| 15 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 797 / 752.8 +/- 5.3 CHANGED -5.5%<br>P: 797 / 411.4 +/- 0.7 CHANGED -48.4% | R: 1149 / 1109.2 +/- 9.4 CHANGED -3.5%<br>P: 1149 / 896.7 +/- 2.5 CHANGED -22.0% | R: -30.6 / -32.1 +/- 0.8<br>P: -30.6 / -54.1 +/- 0.1 | R: 2622 / 2621.0 +/- 7.6<br>P: 2622 / 2634.2 +/- 7.5 | R: 2609 / 2611.5 +/- 7.3<br>P: 2609 / 2614.4 +/- 7.3 | R: 19.62 / 20.41 +/- 0.08 CHANGED +4.0%<br>P: 19.62 / 33.52 +/- 0.07 CHANGED +70.8% | R: 12.8 / 13.22 +/- 0.06 CHANGED +3.2%<br>P: 12.8 / 16.07 +/- 0.05 CHANGED +25.5% |
| 25 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 1077 / 1033.8 +/- 2.0 CHANGED -4.0%<br>P: 1077 / 472.4 +/- 1.2 CHANGED -56.1% | R: 1755 / 1693.1 +/- 15.1 CHANGED -3.5%<br>P: 1755 / 1295.7 +/- 2.4 CHANGED -26.2% | R: -38.6 / -38.9 +/- 0.5<br>P: -38.6 / -63.5 +/- 0.1 | R: 2377 / 2378.3 +/- 9.3<br>P: 2377 / 2401.7 +/- 9.2 | R: 2359 / 2363.7 +/- 9.0<br>P: 2359 / 2367.6 +/- 9.0 | R: 24.22 / 24.61 +/- 0.07<br>P: 24.22 / 47.97 +/- 0.14 CHANGED +98.1% | R: 13.6 / 14.15 +/- 0.06 CHANGED +4.0%<br>P: 13.6 / 18.12 +/- 0.04 CHANGED +33.2% |
| 50 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 3769 / 1508.4 +/- 2.8 CHANGED -60.0%<br>P: 3769 / 540.2 +/- 0.7 CHANGED -85.7% | R: 4049 / 2829.2 +/- 31.2 CHANGED -30.1%<br>P: 4049 / 1950.4 +/- 3.2 CHANGED -51.8% | R: -6.9 / -46.7 +/- 0.6<br>P: -6.9 / -72.3 +/- 0.1 | R: 1757 / 1766.1 +/- 11.2<br>P: 1757 / 1816.8 +/- 11.2 CHANGED +3.4% | R: 1740 / 1742.5 +/- 11.1<br>P: 1740 / 1749.3 +/- 11.1 | R: 27.73 / 31.90 +/- 0.06 CHANGED +15.0%<br>P: 27.73 / 82.61 +/- 0.11 CHANGED +197.9% | R: 15.05 / 16.37 +/- 0.08 CHANGED +8.8%<br>P: 15.05 / 23.20 +/- 0.04 CHANGED +54.1% |
| 75 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 1890 / 1755.1 +/- 1.4 CHANGED -7.1%<br>P: 1890 / 561.3 +/- 0.5 CHANGED -70.3% | R: 4719 / 4238.1 +/- 76.3 CHANGED -10.2%<br>P: 4719 / 2360.0 +/- 5.3 CHANGED -50.0% | R: -60.0 / -58.6 +/- 0.7<br>P: -60.0 / -76.2 +/- 0.1 | R: 1241 / 1245.5 +/- 10.8<br>P: 1241 / 1326.2 +/- 10.8 CHANGED +6.9% | R: 1211 / 1214.1 +/- 10.7<br>P: 1211 / 1224.3 +/- 10.8 | R: 35.97 / 38.05 +/- 0.04 CHANGED +5.8%<br>P: 35.97 / 118.69 +/- 0.11 CHANGED +230.0% | R: 16.81 / 17.93 +/- 0.10 CHANGED +6.6%<br>P: 16.81 / 28.09 +/- 0.07 CHANGED +67.1% |
| 100 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 7231 / 1633.7 +/- 12.2 CHANGED -77.4%<br>P: 7231 / 633.6 +/- 1.9 CHANGED -91.2% | R: 11617 / 4171.3 +/- 11.3 CHANGED -64.1%<br>P: 11617 / 2478.2 +/- 6.1 CHANGED -78.7% | R: -37.8 / -60.8 +/- 0.3<br>P: -37.8 / -74.4 +/- 0.1 | R: 935 / 980.9 +/- 8.0 CHANGED +4.9%<br>P: 935 / 1052.6 +/- 8.1 CHANGED +12.6% | R: 912 / 921.2 +/- 8.1<br>P: 912 / 934.7 +/- 8.1 CHANGED +2.5% | R: 32.41 / 66.47 +/- 0.48 CHANGED +105.1%<br>P: 32.41 / 138.17 +/- 0.45 CHANGED +326.3% | R: 16.93 / 22.00 +/- 0.06 CHANGED +29.9%<br>P: 16.93 / 35.45 +/- 0.10 CHANGED +109.4% |
| 150 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 2309 / 1805.9 +/- 13.9 CHANGED -21.8%<br>P: 2309 / 664.2 +/- 1.9 CHANGED -71.2% | R: 5508 / 5120.7 +/- 10.3 CHANGED -7.0%<br>P: 5508 / 2730.3 +/- 6.9 CHANGED -50.4% | R: -58.1 / -64.7 +/- 0.3<br>P: -58.1 / -75.7 +/- 0.1 | R: 673 / 716.3 +/- 5.2 CHANGED +6.4%<br>P: 673 / 822.6 +/- 5.2 CHANGED +22.2% | R: 626 / 629.5 +/- 5.4<br>P: 626 / 650.8 +/- 5.4 CHANGED +4.0% | R: 47.92 / 90.07 +/- 0.64 CHANGED +88.0%<br>P: 47.92 / 196.36 +/- 0.62 CHANGED +309.8% | R: 23.78 / 26.13 +/- 0.06 CHANGED +9.9%<br>P: 23.78 / 47.51 +/- 0.14 CHANGED +99.8% |
| 200 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 2457 / 1879.5 +/- 13.3 CHANGED -23.5%<br>P: 2457 / 676.0 +/- 1.8 CHANGED -72.5% | R: 6187 / 5869.4 +/- 7.7 CHANGED -5.1%<br>P: 6187 / 2884.8 +/- 3.6 CHANGED -53.4% | R: -60.3 / -68.0 +/- 0.2<br>P: -60.3 / -76.6 +/- 0.1 | R: 542 / 602.1 +/- 4.2 CHANGED +11.1%<br>P: 542 / 743.7 +/- 4.2 CHANGED +37.2% | R: 484 / 486.6 +/- 4.0<br>P: 484 / 516.5 +/- 4.0 CHANGED +6.7% | R: 55.77 / 114.89 +/- 0.81 CHANGED +106.0%<br>P: 55.77 / 256.48 +/- 0.80 CHANGED +359.9% | R: 27.31 / 29.51 +/- 0.04 CHANGED +8.1%<br>P: 27.31 / 59.39 +/- 0.08 CHANGED +117.4% |
| 250 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 29536 / 1945.8 +/- 12.9 CHANGED -93.4%<br>P: 29536 / 687.7 +/- 2.3 CHANGED -97.7% | R: 29243 / 6422.4 +/- 6.6 CHANGED -78.0%<br>P: 29243 / 2986.1 +/- 4.2 CHANGED -89.8% | R: 1.0 / -69.7 +/- 0.2<br>P: 1.0 / -77.0 +/- 0.1 | R: 383 / 545.9 +/- 3.4 CHANGED +42.5%<br>P: 383 / 722.1 +/- 3.4 CHANGED +88.5% | R: 377 / 402.8 +/- 3.2 CHANGED +6.8%<br>P: 377 / 441.2 +/- 3.2 CHANGED +17.0% | R: 26.05 / 138.19 +/- 1.19 CHANGED +430.5%<br>P: 26.05 / 314.35 +/- 1.16 CHANGED +1106.7% | R: 20.13 / 32.84 +/- 0.04 CHANGED +63.2%<br>P: 20.13 / 71.27 +/- 0.12 CHANGED +254.0% |
| 500 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | R: 70684 / 2118.2 +/- 6.6 CHANGED -97.0%<br>P: 70684 / 710.2 +/- 1.1 CHANGED -99.0% | R: 55580 / 8011.7 +/- 2.1 CHANGED -85.6%<br>P: 55580 / 3217.1 +/- 0.9 CHANGED -94.2% | R: 27.2 / -73.6 +/- 0.1<br>P: 27.2 / -77.9 +/- 0.0 | R: 171 / 533.2 +/- 2.0 CHANGED +211.8%<br>P: 171 / 884.4 +/- 2.0 CHANGED +417.2% | R: 202 / 250.1 +/- 1.6 CHANGED +23.8%<br>P: 202 / 334.3 +/- 1.6 CHANGED +65.5% | R: 26.7 / 254.34 +/- 1.11 CHANGED +852.6%<br>P: 26.7 / 605.54 +/- 1.10 CHANGED +2168.0% | R: 23.13 / 46.29 +/- 0.02 CHANGED +100.1%<br>P: 23.13 / 130.48 +/- 0.04 CHANGED +464.1% |

### Table 4.5 / 4.6 summary values (quoted in Abstract, 4.2.5, Table 4.6)

Computed over the sizes where both schemes commit: 10, 15, 25, 50, 75, 100, 150, 200, 250, 500 tx. The old values used all sizes up to 200 (37.6 %) or all ten sizes (71.5 %).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Avg ECDSA TPS advantage, sizes <= 200 tx where measurable (old: 37.6%) | 37.6 | R: 47.3 +/- 0.4<br>P: 67.4 +/- 0.0 | R: **CHANGED +25.8%**<br>P: **CHANGED +79.3%** |
| Falcon vs ECDSA TPS at 500 tx, (F - E)/E (old: +27.2%) | 27.2 | R: -73.6 +/- 0.1<br>P: -77.9 +/- 0.0 | R: **CHANGED -370.4%**<br>P: **CHANGED -386.5%** |
| Falcon vs ECDSA TPS at 250 tx, (F - E)/E (old: parity, +1.0%) | 1.0 | R: -69.7 +/- 0.2<br>P: -77.0 +/- 0.1 | R: **CHANGED -7070.3%**<br>P: **CHANGED -7797.2%** |
| Falcon finality higher than ECDSA, average over measurable sizes (old: 71.5%, all sizes) | 71.5 | R: 187.4 +/- 0.6<br>P: 257.1 +/- 0.3 | R: **CHANGED +162.2%**<br>P: **CHANGED +259.6%** |

### Latency vs load (Falcon, tau = 0.5 s, 60 s; not a numbered thesis table)

Old values from the committed csv/latency_vs_load.csv. Committed blocks are out of 117 rounds run.

With full signatures every transaction, including Kafka padding, carries a 666 B Falcon signature, so blocks above about 90 tx are fragmented. BLOCKED = fewer than half the rounds committed.

| Tx | Committed blocks | Latency ms old / new | Finality ms old / new |
|---|---|---|---|
| 50 | 117.0 +/- 0.0 | R: 64.43 / 91.61 +/- 1.59 **CHANGED +42.2%**<br>P: 64.43 / 142.19 +/- 1.62 **CHANGED +120.7%** | R: 12.72 / 31.97 +/- 0.03 **CHANGED +151.3%**<br>P: 12.72 / 82.55 +/- 0.06 **CHANGED +549.0%** |
| 100 | 117.0 +/- 0.0 | R: 40.7 / 110.91 +/- 0.89 **CHANGED +172.5%**<br>P: 40.7 / 182.44 +/- 0.87 **CHANGED +348.3%** | R: 15.04 / 66.10 +/- 0.38 **CHANGED +339.5%**<br>P: 15.04 / 137.62 +/- 0.36 **CHANGED +815.0%** |
| 250 | 117.0 +/- 0.0 | R: 29.92 / 198.49 +/- 0.93 **CHANGED +563.4%**<br>P: 29.92 / 374.36 +/- 0.92 **CHANGED +1151.2%** | R: 19.66 / 138.56 +/- 0.80 **CHANGED +604.8%**<br>P: 19.66 / 314.44 +/- 0.78 **CHANGED +1499.4%** |
| 500 | 0.0 +/- 0.0 | 27.82 / BLOCKED | 22.69 / BLOCKED |
| 1000 | 0.0 +/- 0.0 | 29.1 / BLOCKED | 26.53 / BLOCKED |

### Section 4.3.2 / Figure 4.11: Quantum attack (15 tx, tau = 3 s, attack at 150 s of 300 s, f = 6)

Committed throughput = committed tx per 30 s window / 30 s (SampleMetrics). Current thesis values: Section 4.3.2 text and Table 4.6 (already the round-2 ten-seed means).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| ECDSA committed tx/s before attack | 4.61 | 4.61 +/- 0.16 | +0.1% |
| ECDSA committed tx/s after attack | 0.00 | 0.00 +/- 0.00 |  |
| Falcon committed tx/s before attack | 4.61 | 4.61 +/- 0.16 | +0.1% |
| Falcon committed tx/s after attack (Table 4.6: 4.70) | 4.70 | 4.70 +/- 0.15 | +0.0% |
| Falcon per-block TPS (Eq. 3.48) before attack | - | R: 750.7 +/- 5.5<br>P: 411.9 +/- 0.7 |  |
| Falcon per-block TPS (Eq. 3.48) after attack | 745.9 | R: 748.9 +/- 6.6<br>P: 411.2 +/- 0.9 | R: +0.4%<br>P: **CHANGED -44.9%** |
| ECDSA per-block TPS (Eq. 3.48) before attack | 1054.4 | R: 1111.4 +/- 15.6<br>P: 898.0 +/- 3.3 | R: **CHANGED +5.4%**<br>P: **CHANGED -14.8%** |
| ECDSA blocks committed after attack | 0 | 0.0 +/- 0.0 |  |

### Section 4.3.1 / Figure 4.10: Byzantine (15 tx, tau = 3 s, 600 s, clearMempool=false)

Ratios over the 199 rounds run. Current thesis values: Section 4.3.1 text (already the round-2 ten-seed means).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| fault-free: committed blocks | 199.0 | 199.0 +/- 0.0 | +0.0% |
| fault-free: success ratio, of 199 rounds run (%) | 100.0 | 100.00 +/- 0.00 | +0.0% |
| fault-free: mean finality, all rows (ms) | 24.41 | R: 20.41 +/- 0.03<br>P: 33.49 +/- 0.06 | R: **CHANGED -16.4%**<br>P: **CHANGED +37.2%** |
| fault-free: mean TPS, all rows | 744.2 | R: 753.0 +/- 4.4<br>P: 411.7 +/- 0.6 | R: +1.2%<br>P: **CHANGED -44.7%** |
| fault-free: forked heights | 0 | 0.0 +/- 0.0 |  |
| Byzantine: committed blocks | 188.3 | 188.3 +/- 2.8 | +0.0% |
| Byzantine: success ratio, of 199 rounds run (%) | 94.6 | 94.62 +/- 1.38 | +0.0% |
| Byzantine: mean finality, all rows (ms) | 24.40 | R: 20.40 +/- 0.04<br>P: 33.47 +/- 0.05 | R: **CHANGED -16.4%**<br>P: **CHANGED +37.2%** |
| Byzantine: mean TPS, all rows | 744.4 | R: 752.7 +/- 3.3<br>P: 412.0 +/- 0.6 | R: +1.1%<br>P: **CHANGED -44.7%** |
| Byzantine: forked heights | 0 | 0.0 +/- 0.0 |  |
| Rounds lost to Byzantine primaries (fault-free - Byzantine) | 10.7 | 10.7 +/- 2.8 | +0.0% |
| Finality difference Byzantine vs fault-free (%) | -0.01 | R: -0.05 +/- 0.29<br>P: -0.07 +/- 0.29 | R: **CHANGED -368.2%**<br>P: **CHANGED -611.8%** |
| Expected corrupted proposals, rounds x 6/20 x 0.15 | 200 x 6/20 x 0.15 = 9 | 199 x 6/20 x 0.15 = 8.96 | |
| With eligibility (K = 50): committed blocks | - | 192.3 +/- 1.4 |  |
| With eligibility (K = 50): success ratio, of 199 rounds (%) | 96.6 | 96.63 +/- 0.71 | +0.0% |
| With eligibility (K = 50): rounds lost (fault-free - eligibility on) | 6.7 | 6.7 +/- 1.4 | +0.0% |
| With eligibility (K = 50): forked heights | - | 0.0 +/- 0.0 |  |

### For reference: Zstd compression actually measured on simulated blocks (3-19 tx)

| Tx | Raw block (bytes) | Measured CR | Measured saving % |
|---|---|---|---|
| 3 | 2975 +/- 0 | 1.003 +/- 0.000 | -0.3 +/- 0.0 |
| 10 | 8016 +/- 1 | 0.981 +/- 0.001 | 1.9 +/- 0.1 |
| 15 | 11616 +/- 1 | 0.974 +/- 0.000 | 2.6 +/- 0.0 |
| 19 | 14496 +/- 1 | 0.972 +/- 0.000 | 2.8 +/- 0.0 |
