
### Section 4.1.1 / Figure 4.1: Topology (15 tx, tau = 3 s, 300 s, fault-free)

Current thesis values: Section 4.1.1 text (already updated to the round-2 ten-seed means). The text quotes no topology TPS.

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| star mean finality (ms) | 20.7 | 29.88 +/- 0.01 | **CHANGED +44.3%** |
| star mean TPS (all rows) | - | 465.6 +/- 0.1 |  |
| star committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh mean finality (ms) | 24.4 | 33.47 +/- 0.08 | **CHANGED +37.2%** |
| mesh mean TPS (all rows) | - | 411.9 +/- 0.9 |  |
| mesh committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| ring mean finality (ms) | 32.1 | 47.36 +/- 0.00 | **CHANGED +47.5%** |
| ring mean TPS (all rows) | - | 298.1 +/- 0.0 |  |
| ring committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh - star finality gap (ms) | 3.7 | 3.59 +/- 0.08 | **CHANGED -3.0%** |

### Table 4.1 / Figure 4.2: TPS vs PQ-DPoL (3-19 tx, tau = 3 s, 300 s, fault-free)

PQ-DPoL values are published (Kim et al., 2024) and fixed. Improvement % = (ours - PQ-DPoL) / PQ-DPoL.

| Tx | Thesis TPS | New TPS mean +/- sd | Change | Thesis improvement % | New improvement % | Committed blocks (of 99) |
|---|---|---|---|---|---|---|
| 3 | 220.19 | 161.10 +/- 0.31 | **CHANGED -26.8%** | 250.3 | 156.3 +/- 0.5 | 99.0 +/- 0.0 |
| 4 | 288.16 | 200.34 +/- 0.35 | **CHANGED -30.5%** | 289.8 | 171.0 +/- 0.5 | 99.0 +/- 0.0 |
| 5 | 342.47 | 233.53 +/- 0.48 | **CHANGED -31.8%** | 306.8 | 177.4 +/- 0.6 | 99.0 +/- 0.0 |
| 6 | 414.94 | 260.90 +/- 0.45 | **CHANGED -37.1%** | 365.8 | 192.9 +/- 0.5 | 99.0 +/- 0.0 |
| 7 | 462.81 | 289.03 +/- 0.51 | **CHANGED -37.5%** | 392.1 | 207.3 +/- 0.5 | 99.0 +/- 0.0 |
| 8 | 479.48 | 309.99 +/- 0.82 | **CHANGED -35.3%** | 351.8 | 192.1 +/- 0.8 | 99.0 +/- 0.0 |
| 9 | 530.68 | 331.82 +/- 0.76 | **CHANGED -37.5%** | 378.5 | 199.2 +/- 0.7 | 99.0 +/- 0.0 |
| 10 | 592.36 | 350.78 +/- 1.10 | **CHANGED -40.8%** | 433.1 | 215.7 +/- 1.0 | 99.0 +/- 0.0 |
| 11 | 819.02 | 368.73 +/- 0.80 | **CHANGED -55.0%** | 608.8 | 219.1 +/- 0.7 | 99.0 +/- 0.0 |
| 12 | 856.33 | 377.90 +/- 1.37 | **CHANGED -55.9%** | 579.3 | 199.8 +/- 1.1 | 99.0 +/- 0.0 |
| 13 | 971.27 | 393.43 +/- 0.88 | **CHANGED -59.5%** | 686.9 | 218.7 +/- 0.7 | 99.0 +/- 0.0 |
| 14 | 907.59 | 397.61 +/- 0.75 | **CHANGED -56.2%** | 621.2 | 215.9 +/- 0.6 | 99.0 +/- 0.0 |
| 15 | 796.59 | 411.39 +/- 0.75 | **CHANGED -48.4%** | 471.5 | 195.1 +/- 0.5 | 99.0 +/- 0.0 |
| 16 | 833.23 | 409.74 +/- 0.99 | **CHANGED -50.8%** | 522.4 | 206.1 +/- 0.7 | 99.0 +/- 0.0 |
| 17 | 832.06 | 423.12 +/- 0.94 | **CHANGED -49.1%** | 513.4 | 211.9 +/- 0.7 | 99.0 +/- 0.0 |
| 18 | 869.59 | 424.87 +/- 1.26 | **CHANGED -51.1%** | 537.7 | 211.6 +/- 0.9 | 99.0 +/- 0.0 |
| 19 | 906.04 | 438.51 +/- 0.81 | **CHANGED -51.6%** | 564.9 | 221.8 +/- 0.6 | 99.0 +/- 0.0 |

### Table 4.1 averages (quoted in Abstract, 4.2.1, 5.2, 5.3)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Average TPS, Falcon-PBFT-Kafka | 654.28 | 340.16 +/- 0.50 | **CHANGED -48.0%** |
| Average TPS, PQ-DPoL (published) | 112.04 | 112.04 +/- 0.00 | -0.0% |
| Average improvement, mean of per-row % (463.2%) | 463.2 | 200.7 +/- 0.4 | **CHANGED -56.7%** |
| Improvement from column averages (483.9%) | 483.9 | 203.6 +/- 0.4 | **CHANGED -57.9%** |
| Improvement at 3 tx (250.3%) | 250.3 | 156.3 +/- 0.5 | **CHANGED -37.6%** |
| TPS at 3 tx (220.19) | 220.19 | 161.10 +/- 0.31 | **CHANGED -26.8%** |
| TPS at 19 tx (906.04) | 906.04 | 438.51 +/- 0.81 | **CHANGED -51.6%** |
| Maximum per-row improvement (old: 686.9% at 13 tx) | 686.9 at 13 | 221.8 at 19 tx | **CHANGED** |

**Is the 3-19 tx TPS series monotonic (proposal-anchored)?** No: mean TPS falls at 16 tx (411.4 -> 409.7). Per seed: seed 1: not, seed 2: not, seed 3: not, seed 4: not, seed 5: not, seed 6: not, seed 7: not, seed 8: not, seed 9: not, seed 10: not.


### Table 4.2 / Figure 4.3: Transaction latency (3-19 tx)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| latency at 3 tx (ms) | 2911.28 | 2917.08 +/- 4.74 | +0.2% |
| latency at 4 tx (ms) | 2888.96 | 2893.94 +/- 4.29 | +0.2% |
| latency at 5 tx (ms) | 2865.21 | 2869.93 +/- 4.36 | +0.2% |
| latency at 6 tx (ms) | 2840.55 | 2846.22 +/- 4.60 | +0.2% |
| latency at 7 tx (ms) | 2818.85 | 2821.94 +/- 4.55 | +0.1% |
| latency at 8 tx (ms) | 2795.01 | 2798.91 +/- 4.87 | +0.1% |
| latency at 9 tx (ms) | 2769.49 | 2774.93 +/- 5.31 | +0.2% |
| latency at 10 tx (ms) | 2744.59 | 2751.08 +/- 5.60 | +0.2% |
| latency at 11 tx (ms) | 2719.00 | 2727.49 +/- 5.95 | +0.3% |
| latency at 12 tx (ms) | 2694.00 | 2704.31 +/- 6.37 | +0.4% |
| latency at 13 tx (ms) | 2669.80 | 2681.09 +/- 6.62 | +0.4% |
| latency at 14 tx (ms) | 2645.31 | 2657.98 +/- 7.05 | +0.5% |
| latency at 15 tx (ms) | 2621.46 | 2634.15 +/- 7.55 | +0.5% |
| latency at 16 tx (ms) | 2597.01 | 2611.81 +/- 8.07 | +0.6% |
| latency at 17 tx (ms) | 2573.08 | 2587.96 +/- 8.50 | +0.6% |
| latency at 18 tx (ms) | 2548.81 | 2565.88 +/- 8.73 | +0.7% |
| latency at 19 tx (ms) | 2524.18 | 2541.93 +/- 8.91 | +0.7% |
| Average latency (ms) | 2719.21 | 2728.63 +/- 5.97 | +0.3% |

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
| finality, 5 validators (ms) | 5.11 | 5.96 +/- 0.02 | **CHANGED +16.6%** |
| committed blocks, 5 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 10 validators (ms) | 11.59 | 12.65 +/- 0.07 | **CHANGED +9.1%** |
| committed blocks, 10 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 20 validators (ms) | 24.20 | 33.46 +/- 0.12 | **CHANGED +38.2%** |
| committed blocks, 20 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 50 validators (ms) | 89.98 | 135.58 +/- 0.17 | **CHANGED +50.7%** |
| committed blocks, 50 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| Improvement vs PoTE at 5 validators, (50 - x)/50 (%) | 89.8 | 88.1 +/- 0.0 | -1.9% |
| Improvement vs PoTE at 50 validators, (90 - x)/90 (%) | 0.0 | -50.6 +/- 0.2 | **CHANGED** |
| Table 'Average' = mean of 5 and 50 validators (ms) | 47.55 | 70.77 +/- 0.08 | **CHANGED +48.8%** |
| Improvement vs PoTE average 70 ms, same two points (%) | 32.1 | -1.1 +/- 0.1 | **CHANGED -103.4%** |
| For reference: mean of all four finality values (ms) (thesis values give 32.72) | 32.72 | 46.91 +/- 0.04 | **CHANGED +43.4%** |
| Finality growth 5 -> 50 validators (x-fold) | 17.6 | 22.76 +/- 0.09 | **CHANGED +29.3%** |
| Scaling exponent b in finality ~ n^b, log(f50/f5)/log(10) | 1.25 | 1.357 +/- 0.002 | **CHANGED +8.6%** |
| Finality range at 20 validators: minimum row (ms) | 9.48 | 29.32 +/- 0.65 | **CHANGED +209.3%** |
| Finality range at 20 validators: maximum row (ms) | 55.57 | 36.89 +/- 0.42 | **CHANGED -33.6%** |

### Table 4.5 / Figure 4.6: Falcon-512 vs ECDSA (tau = 3 s, 300 s, fault-free)

Committed blocks are out of 99 rounds run. Full signatures (binary, every tx signed) and application-level fragmentation: Falcon Pre-Prepares above 65,507 B are sent as 2-6 fragments. BLOCKED would mean fewer than half the rounds committed.

| Tx | Falcon blocks | ECDSA blocks | Falcon TPS thesis / new | ECDSA TPS thesis / new | dTPS % thesis / new | Falcon lat ms thesis / new | ECDSA lat ms thesis / new | Falcon fin ms thesis / new | ECDSA fin ms thesis / new |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1034 / 350.8 +/- 1.1 CHANGED -66.1% | 1131 / 655.0 +/- 1.5 CHANGED -42.1% | -8.5 / -46.4 +/- 0.2 | 2741 / 2751.1 +/- 5.6 | 2733 / 2737.4 +/- 5.4 | 15.68 / 26.58 +/- 0.09 CHANGED +69.5% | 10.89 / 14.86 +/- 0.04 CHANGED +36.4% |
| 15 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 797 / 411.4 +/- 0.7 CHANGED -48.4% | 1149 / 896.7 +/- 2.5 CHANGED -22.0% | -30.6 / -54.1 +/- 0.1 | 2622 / 2634.2 +/- 7.5 | 2609 / 2614.4 +/- 7.3 | 19.62 / 33.52 +/- 0.07 CHANGED +70.8% | 12.8 / 16.07 +/- 0.05 CHANGED +25.5% |
| 25 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1077 / 472.4 +/- 1.2 CHANGED -56.1% | 1755 / 1295.7 +/- 2.4 CHANGED -26.2% | -38.6 / -63.5 +/- 0.1 | 2377 / 2401.7 +/- 9.2 | 2359 / 2367.6 +/- 9.0 | 24.22 / 47.97 +/- 0.14 CHANGED +98.1% | 13.6 / 18.12 +/- 0.04 CHANGED +33.2% |
| 50 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 3769 / 540.2 +/- 0.7 CHANGED -85.7% | 4049 / 1950.4 +/- 3.2 CHANGED -51.8% | -6.9 / -72.3 +/- 0.1 | 1757 / 1816.8 +/- 11.2 CHANGED +3.4% | 1740 / 1749.3 +/- 11.1 | 27.73 / 82.61 +/- 0.11 CHANGED +197.9% | 15.05 / 23.20 +/- 0.04 CHANGED +54.1% |
| 75 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1890 / 561.3 +/- 0.5 CHANGED -70.3% | 4719 / 2360.0 +/- 5.3 CHANGED -50.0% | -60.0 / -76.2 +/- 0.1 | 1241 / 1326.2 +/- 10.8 CHANGED +6.9% | 1211 / 1224.3 +/- 10.8 | 35.97 / 118.69 +/- 0.11 CHANGED +230.0% | 16.81 / 28.09 +/- 0.07 CHANGED +67.1% |
| 100 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 7231 / 633.6 +/- 1.9 CHANGED -91.2% | 11617 / 2478.2 +/- 6.1 CHANGED -78.7% | -37.8 / -74.4 +/- 0.1 | 935 / 1052.6 +/- 8.1 CHANGED +12.6% | 912 / 934.7 +/- 8.1 CHANGED +2.5% | 32.41 / 138.17 +/- 0.45 CHANGED +326.3% | 16.93 / 35.45 +/- 0.10 CHANGED +109.4% |
| 150 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 2309 / 664.2 +/- 1.9 CHANGED -71.2% | 5508 / 2730.3 +/- 6.9 CHANGED -50.4% | -58.1 / -75.7 +/- 0.1 | 673 / 822.6 +/- 5.2 CHANGED +22.2% | 626 / 650.8 +/- 5.4 CHANGED +4.0% | 47.92 / 196.36 +/- 0.62 CHANGED +309.8% | 23.78 / 47.51 +/- 0.14 CHANGED +99.8% |
| 200 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 2457 / 676.0 +/- 1.8 CHANGED -72.5% | 6187 / 2884.8 +/- 3.6 CHANGED -53.4% | -60.3 / -76.6 +/- 0.1 | 542 / 743.7 +/- 4.2 CHANGED +37.2% | 484 / 516.5 +/- 4.0 CHANGED +6.7% | 55.77 / 256.48 +/- 0.80 CHANGED +359.9% | 27.31 / 59.39 +/- 0.08 CHANGED +117.4% |
| 250 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 29536 / 687.7 +/- 2.3 CHANGED -97.7% | 29243 / 2986.1 +/- 4.2 CHANGED -89.8% | 1.0 / -77.0 +/- 0.1 | 383 / 722.1 +/- 3.4 CHANGED +88.5% | 377 / 441.2 +/- 3.2 CHANGED +17.0% | 26.05 / 314.35 +/- 1.16 CHANGED +1106.7% | 20.13 / 71.27 +/- 0.12 CHANGED +254.0% |
| 500 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 70684 / 710.2 +/- 1.1 CHANGED -99.0% | 55580 / 3217.1 +/- 0.9 CHANGED -94.2% | 27.2 / -77.9 +/- 0.0 | 171 / 884.4 +/- 2.0 CHANGED +417.2% | 202 / 334.3 +/- 1.6 CHANGED +65.5% | 26.7 / 605.54 +/- 1.10 CHANGED +2168.0% | 23.13 / 130.48 +/- 0.04 CHANGED +464.1% |

### Table 4.5 / 4.6 summary values (quoted in Abstract, 4.2.5, Table 4.6)

Computed over the sizes where both schemes commit: 10, 15, 25, 50, 75, 100, 150, 200, 250, 500 tx. The old values used all sizes up to 200 (37.6 %) or all ten sizes (71.5 %).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Avg ECDSA TPS advantage, sizes <= 200 tx where measurable (old: 37.6%) | 37.6 | 67.4 +/- 0.0 | **CHANGED +79.3%** |
| Falcon vs ECDSA TPS at 500 tx, (F - E)/E (old: +27.2%) | 27.2 | -77.9 +/- 0.0 | **CHANGED -386.5%** |
| Falcon vs ECDSA TPS at 250 tx, (F - E)/E (old: parity, +1.0%) | 1.0 | -77.0 +/- 0.1 | **CHANGED -7797.2%** |
| Falcon finality higher than ECDSA, average over measurable sizes (old: 71.5%, all sizes) | 71.5 | 257.1 +/- 0.3 | **CHANGED +259.6%** |

### Latency vs load (Falcon, tau = 0.5 s, 60 s; not a numbered thesis table)

Old values from the committed csv/latency_vs_load.csv. Committed blocks are out of 117 rounds run.

With full signatures every transaction, including Kafka padding, carries a 666 B Falcon signature, so blocks above about 90 tx are fragmented. BLOCKED = fewer than half the rounds committed.

| Tx | Committed blocks | Latency ms old / new | Finality ms old / new |
|---|---|---|---|
| 50 | 117.0 +/- 0.0 | 64.43 / 142.19 +/- 1.62 **CHANGED +120.7%** | 12.72 / 82.55 +/- 0.06 **CHANGED +549.0%** |
| 100 | 117.0 +/- 0.0 | 40.7 / 182.44 +/- 0.87 **CHANGED +348.3%** | 15.04 / 137.62 +/- 0.36 **CHANGED +815.0%** |
| 250 | 117.0 +/- 0.0 | 29.92 / 374.36 +/- 0.92 **CHANGED +1151.2%** | 19.66 / 314.44 +/- 0.78 **CHANGED +1499.4%** |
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
| Falcon per-block TPS (Eq. 3.56) before attack | - | 411.9 +/- 0.7 |  |
| Falcon per-block TPS (Eq. 3.56) after attack | 745.9 | 411.2 +/- 0.9 | **CHANGED -44.9%** |
| ECDSA per-block TPS (Eq. 3.56) before attack | 1054.4 | 898.0 +/- 3.3 | **CHANGED -14.8%** |
| ECDSA blocks committed after attack | 0 | 0.0 +/- 0.0 |  |

### Section 4.3.1 / Figure 4.10: Byzantine (15 tx, tau = 3 s, 600 s, clearMempool=false)

Ratios over the 199 rounds run. Current thesis values: Section 4.3.1 text (already the round-2 ten-seed means).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| fault-free: committed blocks | 199.0 | 199.0 +/- 0.0 | +0.0% |
| fault-free: success ratio, of 199 rounds run (%) | 100.0 | 100.00 +/- 0.00 | +0.0% |
| fault-free: mean finality, all rows (ms) | 24.41 | 33.49 +/- 0.06 | **CHANGED +37.2%** |
| fault-free: mean TPS, all rows | 744.2 | 411.7 +/- 0.6 | **CHANGED -44.7%** |
| fault-free: forked heights | 0 | 0.0 +/- 0.0 |  |
| Byzantine: committed blocks | 188.3 | 188.3 +/- 2.8 | +0.0% |
| Byzantine: success ratio, of 199 rounds run (%) | 94.6 | 94.62 +/- 1.38 | +0.0% |
| Byzantine: mean finality, all rows (ms) | 24.40 | 33.47 +/- 0.05 | **CHANGED +37.2%** |
| Byzantine: mean TPS, all rows | 744.4 | 412.0 +/- 0.6 | **CHANGED -44.7%** |
| Byzantine: forked heights | 0 | 0.0 +/- 0.0 |  |
| Rounds lost to Byzantine primaries (fault-free - Byzantine) | 10.7 | 10.7 +/- 2.8 | +0.0% |
| Finality difference Byzantine vs fault-free (%) | -0.01 | -0.07 +/- 0.29 | **CHANGED -611.8%** |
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
