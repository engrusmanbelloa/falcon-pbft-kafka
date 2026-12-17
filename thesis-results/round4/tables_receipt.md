
### Section 4.1.1 / Figure 4.1: Topology (15 tx, tau = 3 s, 300 s, fault-free)

Current thesis values: Section 4.1.1 text (already updated to the round-2 ten-seed means). The text quotes no topology TPS.

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| star mean finality (ms) | 20.7 | 16.71 +/- 0.00 | **CHANGED -19.3%** |
| star mean TPS (all rows) | - | 859.5 +/- 0.1 |  |
| star committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh mean finality (ms) | 24.4 | 20.39 +/- 0.05 | **CHANGED -16.4%** |
| mesh mean TPS (all rows) | - | 754.8 +/- 6.4 |  |
| mesh committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| ring mean finality (ms) | 32.1 | 32.09 +/- 0.00 | -0.0% |
| ring mean TPS (all rows) | - | 441.3 +/- 0.0 |  |
| ring committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh - star finality gap (ms) | 3.7 | 3.68 +/- 0.05 | -0.5% |

### Table 4.1 / Figure 4.2: TPS vs PQ-DPoL (3-19 tx, tau = 3 s, 300 s, fault-free)

PQ-DPoL values are published (Kim et al., 2024) and fixed. Improvement % = (ours - PQ-DPoL) / PQ-DPoL.

| Tx | Thesis TPS | New TPS mean +/- sd | Change | Thesis improvement % | New improvement % | Committed blocks (of 99) |
|---|---|---|---|---|---|---|
| 3 | 220.19 | 213.15 +/- 2.60 | **CHANGED -3.2%** | 250.3 | 239.1 +/- 4.1 | 99.0 +/- 0.0 |
| 4 | 288.16 | 270.38 +/- 2.82 | **CHANGED -6.2%** | 289.8 | 265.7 +/- 3.8 | 99.0 +/- 0.0 |
| 5 | 342.47 | 335.70 +/- 4.68 | -2.0% | 306.8 | 298.8 +/- 5.6 | 99.0 +/- 0.0 |
| 6 | 414.94 | 391.88 +/- 6.22 | **CHANGED -5.6%** | 365.8 | 339.9 +/- 7.0 | 99.0 +/- 0.0 |
| 7 | 462.81 | 419.46 +/- 5.13 | **CHANGED -9.4%** | 392.1 | 346.0 +/- 5.5 | 99.0 +/- 0.0 |
| 8 | 479.48 | 467.47 +/- 5.21 | **CHANGED -2.5%** | 351.8 | 340.5 +/- 4.9 | 99.0 +/- 0.0 |
| 9 | 530.68 | 503.23 +/- 6.06 | **CHANGED -5.2%** | 378.5 | 353.8 +/- 5.5 | 99.0 +/- 0.0 |
| 10 | 592.36 | 690.92 +/- 19.27 | **CHANGED +16.6%** | 433.1 | 521.8 +/- 17.3 | 99.0 +/- 0.0 |
| 11 | 819.02 | 734.53 +/- 15.84 | **CHANGED -10.3%** | 608.8 | 535.7 +/- 13.7 | 99.0 +/- 0.0 |
| 12 | 856.33 | 802.58 +/- 27.69 | **CHANGED -6.3%** | 579.3 | 536.7 +/- 22.0 | 99.0 +/- 0.0 |
| 13 | 971.27 | 824.16 +/- 29.72 | **CHANGED -15.1%** | 686.9 | 567.7 +/- 24.1 | 99.0 +/- 0.0 |
| 14 | 907.59 | 723.57 +/- 3.89 | **CHANGED -20.3%** | 621.2 | 474.9 +/- 3.1 | 99.0 +/- 0.0 |
| 15 | 796.59 | 752.80 +/- 5.26 | **CHANGED -5.5%** | 471.5 | 440.1 +/- 3.8 | 99.0 +/- 0.0 |
| 16 | 833.23 | 762.72 +/- 2.40 | **CHANGED -8.5%** | 522.4 | 469.7 +/- 1.8 | 99.0 +/- 0.0 |
| 17 | 832.06 | 796.60 +/- 1.53 | **CHANGED -4.3%** | 513.4 | 487.2 +/- 1.1 | 99.0 +/- 0.0 |
| 18 | 869.59 | 827.89 +/- 3.94 | **CHANGED -4.8%** | 537.7 | 507.1 +/- 2.9 | 99.0 +/- 0.0 |
| 19 | 906.04 | 860.38 +/- 2.31 | **CHANGED -5.0%** | 564.9 | 531.4 +/- 1.7 | 99.0 +/- 0.0 |

### Table 4.1 averages (quoted in Abstract, 4.2.1, 5.2, 5.3)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Average TPS, Falcon-PBFT-Kafka | 654.28 | 610.44 +/- 2.25 | **CHANGED -6.7%** |
| Average TPS, PQ-DPoL (published) | 112.04 | 112.04 +/- 0.00 | -0.0% |
| Average improvement, mean of per-row % (463.2%) | 463.2 | 426.8 +/- 2.0 | **CHANGED -7.9%** |
| Improvement from column averages (483.9%) | 483.9 | 444.8 +/- 2.0 | **CHANGED -8.1%** |
| Improvement at 3 tx (250.3%) | 250.3 | 239.1 +/- 4.1 | **CHANGED -4.5%** |
| TPS at 3 tx (220.19) | 220.19 | 213.15 +/- 2.60 | **CHANGED -3.2%** |
| TPS at 19 tx (906.04) | 906.04 | 860.38 +/- 2.31 | **CHANGED -5.0%** |
| Maximum per-row improvement (old: 686.9% at 13 tx) | 686.9 at 13 | 567.7 at 13 tx | **CHANGED** |

**Is the 3-19 tx TPS series monotonic (receipt-anchored)?** No: mean TPS falls at 14 tx (824.2 -> 723.6). Per seed: seed 1: not, seed 2: not, seed 3: not, seed 4: not, seed 5: not, seed 6: not, seed 7: not, seed 8: not, seed 9: not, seed 10: not.


### Table 4.2 / Figure 4.3: Transaction latency (3-19 tx)

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| latency at 3 tx (ms) | 2911.28 | 2913.14 +/- 4.73 | +0.1% |
| latency at 4 tx (ms) | 2888.96 | 2889.43 +/- 4.28 | +0.0% |
| latency at 5 tx (ms) | 2865.21 | 2864.49 +/- 4.35 | -0.0% |
| latency at 6 tx (ms) | 2840.55 | 2839.85 +/- 4.59 | -0.0% |
| latency at 7 tx (ms) | 2818.85 | 2815.51 +/- 4.54 | -0.1% |
| latency at 8 tx (ms) | 2795.01 | 2791.67 +/- 4.86 | -0.1% |
| latency at 9 tx (ms) | 2769.49 | 2767.18 +/- 5.30 | -0.1% |
| latency at 10 tx (ms) | 2744.59 | 2741.77 +/- 5.55 | -0.1% |
| latency at 11 tx (ms) | 2719.00 | 2717.48 +/- 5.89 | -0.1% |
| latency at 12 tx (ms) | 2694.00 | 2693.01 +/- 6.39 | -0.0% |
| latency at 13 tx (ms) | 2669.80 | 2669.34 +/- 6.64 | -0.0% |
| latency at 14 tx (ms) | 2645.31 | 2645.40 +/- 7.07 | +0.0% |
| latency at 15 tx (ms) | 2621.46 | 2621.04 +/- 7.58 | -0.0% |
| latency at 16 tx (ms) | 2597.01 | 2597.36 +/- 8.06 | +0.0% |
| latency at 17 tx (ms) | 2573.08 | 2572.92 +/- 8.44 | -0.0% |
| latency at 18 tx (ms) | 2548.81 | 2549.42 +/- 8.69 | +0.0% |
| latency at 19 tx (ms) | 2524.18 | 2524.99 +/- 8.88 | +0.0% |
| Average latency (ms) | 2719.21 | 2718.47 +/- 5.95 | -0.0% |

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
| finality, 5 validators (ms) | 5.11 | 3.88 +/- 0.02 | **CHANGED -24.0%** |
| committed blocks, 5 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 10 validators (ms) | 11.59 | 7.82 +/- 0.06 | **CHANGED -32.5%** |
| committed blocks, 10 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 20 validators (ms) | 24.20 | 20.38 +/- 0.07 | **CHANGED -15.8%** |
| committed blocks, 20 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 50 validators (ms) | 89.98 | 83.10 +/- 0.17 | **CHANGED -7.6%** |
| committed blocks, 50 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| Improvement vs PoTE at 5 validators, (50 - x)/50 (%) | 89.8 | 92.2 +/- 0.0 | **CHANGED +2.7%** |
| Improvement vs PoTE at 50 validators, (90 - x)/90 (%) | 0.0 | 7.7 +/- 0.2 | **CHANGED** |
| Table 'Average' = mean of 5 and 50 validators (ms) | 47.55 | 43.49 +/- 0.09 | **CHANGED -8.5%** |
| Improvement vs PoTE average 70 ms, same two points (%) | 32.1 | 37.9 +/- 0.1 | **CHANGED +18.0%** |
| For reference: mean of all four finality values (ms) (thesis values give 32.72) | 32.72 | 28.80 +/- 0.05 | **CHANGED -12.0%** |
| Finality growth 5 -> 50 validators (x-fold) | 17.6 | 21.40 +/- 0.11 | **CHANGED +21.6%** |
| Scaling exponent b in finality ~ n^b, log(f50/f5)/log(10) | 1.25 | 1.330 +/- 0.002 | **CHANGED +6.4%** |
| Finality range at 20 validators: minimum row (ms) | 9.48 | 5.51 +/- 1.95 | **CHANGED -41.9%** |
| Finality range at 20 validators: maximum row (ms) | 55.57 | 36.14 +/- 0.84 | **CHANGED -35.0%** |

### Table 4.5 / Figure 4.6: Falcon-512 vs ECDSA (tau = 3 s, 300 s, fault-free)

Committed blocks are out of 99 rounds run. Full signatures (binary, every tx signed) and application-level fragmentation: Falcon Pre-Prepares above 65,507 B are sent as 2-6 fragments. BLOCKED would mean fewer than half the rounds committed.

| Tx | Falcon blocks | ECDSA blocks | Falcon TPS thesis / new | ECDSA TPS thesis / new | dTPS % thesis / new | Falcon lat ms thesis / new | ECDSA lat ms thesis / new | Falcon fin ms thesis / new | ECDSA fin ms thesis / new |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1034 / 690.9 +/- 19.3 CHANGED -33.2% | 1131 / 754.8 +/- 7.7 CHANGED -33.3% | -8.5 / -8.5 +/- 2.6 | 2741 / 2741.8 +/- 5.6 | 2733 / 2735.6 +/- 5.4 | 15.68 / 17.27 +/- 0.11 CHANGED +10.1% | 10.89 / 13.03 +/- 0.07 CHANGED +19.6% |
| 15 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 797 / 752.8 +/- 5.3 CHANGED -5.5% | 1149 / 1109.2 +/- 9.4 CHANGED -3.5% | -30.6 / -32.1 +/- 0.8 | 2622 / 2621.0 +/- 7.6 | 2609 / 2611.5 +/- 7.3 | 19.62 / 20.41 +/- 0.08 CHANGED +4.0% | 12.8 / 13.22 +/- 0.06 CHANGED +3.2% |
| 25 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1077 / 1033.8 +/- 2.0 CHANGED -4.0% | 1755 / 1693.1 +/- 15.1 CHANGED -3.5% | -38.6 / -38.9 +/- 0.5 | 2377 / 2378.3 +/- 9.3 | 2359 / 2363.7 +/- 9.0 | 24.22 / 24.61 +/- 0.07 | 13.6 / 14.15 +/- 0.06 CHANGED +4.0% |
| 50 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 3769 / 1508.4 +/- 2.8 CHANGED -60.0% | 4049 / 2829.2 +/- 31.2 CHANGED -30.1% | -6.9 / -46.7 +/- 0.6 | 1757 / 1766.1 +/- 11.2 | 1740 / 1742.5 +/- 11.1 | 27.73 / 31.90 +/- 0.06 CHANGED +15.0% | 15.05 / 16.37 +/- 0.08 CHANGED +8.8% |
| 75 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1890 / 1755.1 +/- 1.4 CHANGED -7.1% | 4719 / 4238.1 +/- 76.3 CHANGED -10.2% | -60.0 / -58.6 +/- 0.7 | 1241 / 1245.5 +/- 10.8 | 1211 / 1214.1 +/- 10.7 | 35.97 / 38.05 +/- 0.04 CHANGED +5.8% | 16.81 / 17.93 +/- 0.10 CHANGED +6.6% |
| 100 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 7231 / 1633.7 +/- 12.2 CHANGED -77.4% | 11617 / 4171.3 +/- 11.3 CHANGED -64.1% | -37.8 / -60.8 +/- 0.3 | 935 / 980.9 +/- 8.0 CHANGED +4.9% | 912 / 921.2 +/- 8.1 | 32.41 / 66.47 +/- 0.48 CHANGED +105.1% | 16.93 / 22.00 +/- 0.06 CHANGED +29.9% |
| 150 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 2309 / 1805.9 +/- 13.9 CHANGED -21.8% | 5508 / 5120.7 +/- 10.3 CHANGED -7.0% | -58.1 / -64.7 +/- 0.3 | 673 / 716.3 +/- 5.2 CHANGED +6.4% | 626 / 629.5 +/- 5.4 | 47.92 / 90.07 +/- 0.64 CHANGED +88.0% | 23.78 / 26.13 +/- 0.06 CHANGED +9.9% |
| 200 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 2457 / 1879.5 +/- 13.3 CHANGED -23.5% | 6187 / 5869.4 +/- 7.7 CHANGED -5.1% | -60.3 / -68.0 +/- 0.2 | 542 / 602.1 +/- 4.2 CHANGED +11.1% | 484 / 486.6 +/- 4.0 | 55.77 / 114.89 +/- 0.81 CHANGED +106.0% | 27.31 / 29.51 +/- 0.04 CHANGED +8.1% |
| 250 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 29536 / 1945.8 +/- 12.9 CHANGED -93.4% | 29243 / 6422.4 +/- 6.6 CHANGED -78.0% | 1.0 / -69.7 +/- 0.2 | 383 / 545.9 +/- 3.4 CHANGED +42.5% | 377 / 402.8 +/- 3.2 CHANGED +6.8% | 26.05 / 138.19 +/- 1.19 CHANGED +430.5% | 20.13 / 32.84 +/- 0.04 CHANGED +63.2% |
| 500 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 70684 / 2118.2 +/- 6.6 CHANGED -97.0% | 55580 / 8011.7 +/- 2.1 CHANGED -85.6% | 27.2 / -73.6 +/- 0.1 | 171 / 533.2 +/- 2.0 CHANGED +211.8% | 202 / 250.1 +/- 1.6 CHANGED +23.8% | 26.7 / 254.34 +/- 1.11 CHANGED +852.6% | 23.13 / 46.29 +/- 0.02 CHANGED +100.1% |

### Table 4.5 / 4.6 summary values (quoted in Abstract, 4.2.5, Table 4.6)

Computed over the sizes where both schemes commit: 10, 15, 25, 50, 75, 100, 150, 200, 250, 500 tx. The old values used all sizes up to 200 (37.6 %) or all ten sizes (71.5 %).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Avg ECDSA TPS advantage, sizes <= 200 tx where measurable (old: 37.6%) | 37.6 | 47.3 +/- 0.4 | **CHANGED +25.8%** |
| Falcon vs ECDSA TPS at 500 tx, (F - E)/E (old: +27.2%) | 27.2 | -73.6 +/- 0.1 | **CHANGED -370.4%** |
| Falcon vs ECDSA TPS at 250 tx, (F - E)/E (old: parity, +1.0%) | 1.0 | -69.7 +/- 0.2 | **CHANGED -7070.3%** |
| Falcon finality higher than ECDSA, average over measurable sizes (old: 71.5%, all sizes) | 71.5 | 187.4 +/- 0.6 | **CHANGED +162.2%** |

### Latency vs load (Falcon, tau = 0.5 s, 60 s; not a numbered thesis table)

Old values from the committed csv/latency_vs_load.csv. Committed blocks are out of 117 rounds run.

With full signatures every transaction, including Kafka padding, carries a 666 B Falcon signature, so blocks above about 90 tx are fragmented. BLOCKED = fewer than half the rounds committed.

| Tx | Committed blocks | Latency ms old / new | Finality ms old / new |
|---|---|---|---|
| 50 | 117.0 +/- 0.0 | 64.43 / 91.61 +/- 1.59 **CHANGED +42.2%** | 12.72 / 31.97 +/- 0.03 **CHANGED +151.3%** |
| 100 | 117.0 +/- 0.0 | 40.7 / 110.91 +/- 0.89 **CHANGED +172.5%** | 15.04 / 66.10 +/- 0.38 **CHANGED +339.5%** |
| 250 | 117.0 +/- 0.0 | 29.92 / 198.49 +/- 0.93 **CHANGED +563.4%** | 19.66 / 138.56 +/- 0.80 **CHANGED +604.8%** |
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
| Falcon per-block TPS (Eq. 3.48) before attack | - | 750.7 +/- 5.5 |  |
| Falcon per-block TPS (Eq. 3.48) after attack | 745.9 | 748.9 +/- 6.6 | +0.4% |
| ECDSA per-block TPS (Eq. 3.48) before attack | 1054.4 | 1111.4 +/- 15.6 | **CHANGED +5.4%** |
| ECDSA blocks committed after attack | 0 | 0.0 +/- 0.0 |  |

### Section 4.3.1 / Figure 4.10: Byzantine (15 tx, tau = 3 s, 600 s, clearMempool=false)

Ratios over the 199 rounds run. Current thesis values: Section 4.3.1 text (already the round-2 ten-seed means).

| Quantity | Current thesis value | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| fault-free: committed blocks | 199.0 | 199.0 +/- 0.0 | +0.0% |
| fault-free: success ratio, of 199 rounds run (%) | 100.0 | 100.00 +/- 0.00 | +0.0% |
| fault-free: mean finality, all rows (ms) | 24.41 | 20.41 +/- 0.03 | **CHANGED -16.4%** |
| fault-free: mean TPS, all rows | 744.2 | 753.0 +/- 4.4 | +1.2% |
| fault-free: forked heights | 0 | 0.0 +/- 0.0 |  |
| Byzantine: committed blocks | 188.3 | 188.3 +/- 2.8 | +0.0% |
| Byzantine: success ratio, of 199 rounds run (%) | 94.6 | 94.62 +/- 1.38 | +0.0% |
| Byzantine: mean finality, all rows (ms) | 24.40 | 20.40 +/- 0.04 | **CHANGED -16.4%** |
| Byzantine: mean TPS, all rows | 744.4 | 752.7 +/- 3.3 | +1.1% |
| Byzantine: forked heights | 0 | 0.0 +/- 0.0 |  |
| Rounds lost to Byzantine primaries (fault-free - Byzantine) | 10.7 | 10.7 +/- 2.8 | +0.0% |
| Finality difference Byzantine vs fault-free (%) | -0.01 | -0.05 +/- 0.29 | **CHANGED -368.2%** |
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
