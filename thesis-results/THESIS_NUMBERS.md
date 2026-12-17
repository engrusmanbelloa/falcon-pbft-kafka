# Thesis numbers after the simulator fixes

Every Chapter 4 result set has been re-run with the fixed simulator, over seeds 1 to 10.

**How to read the tables.**
- **Old** is the value printed in the thesis.
- **New** is the mean +/- sample standard deviation over the 10 seeds.
- Any value that moved by more than 2 % is marked **CHANGED**.
- Values are computed exactly as the thesis computed them, in `plot-results.py`: the
  mean over **all rows of all 20 nodes** in the per-block CSV, per run. The two
  exceptions are listed under "Method".

**Simulator changes in force** (details in `scratch/qchain/ELIGIBILITY_CHANGES.md`):
1. ARP caches are pre-populated before round 1. Before this fix, the first-round
   proposal was partly lost.
2. Chain linkage: `previousHash` is checked before voting and before appending.
   Before this fix, chains could silently fork.
3. Only the scheduled primary may propose.
4. **TPS signing delay**: every node now uses the primary's delay (`tx x 0.2 ms`).
   Before, a node that had not yet been primary used 0, which overstated TPS by about
   1 to 13 %.

Eligibility is **off** in every run except the "with eligibility" Byzantine rows.

**Reproduce:**
```
./ns3 build qchain-simulator
scratch/qchain/run_thesis.sh thesis-results/runs 10
python3 scratch/qchain/analyze_thesis.py thesis-results/runs thesis-results/pooled thesis-results/tables.md
MPLBACKEND=Agg python3 plot-results.py --data-dir thesis-results/pooled --out-dir thesis-results/figures
```
The new figures are in `thesis-results/figures/`. The old figures were not touched.

## Headline numbers (the values the Abstract, Chapter 4 and Chapter 5 quote)

| Thesis value | Where quoted | New, mean +/- sd over 10 seeds | Status |
|---|---|---|---|
| **654.28 TPS** average | Abstract, 4.2.1, Table 4.1, 5.2, 5.3 | **582.69 +/- 1.46** | **CHANGED -10.9 %** |
| 112.04 TPS PQ-DPoL | same | 112.04 (published, fixed) | unchanged |
| **463.2 %** improvement (mean of rows) | Abstract, 4.2.1, Table 4.1, 5.3 | **404.7 +/- 1.5 %** | **CHANGED** |
| 483.9 % (from column averages) | Table 4.1 note | 420.1 +/- 1.3 % | **CHANGED** |
| 250.3 % to 686.9 % (max at 13 tx) | 4.2.1 | 208.6 % to 555.9 % (max at 19 tx) | **CHANGED** |
| 2,719.21 ms average latency | 4.2.2, Table 4.2 | 2,722.24 +/- 5.97 ms | +0.1 % |
| 74 uWh / 7.29 uWh per tx; 47 % | 4.2.3, Table 4.3 | identical (formula) | unchanged |
| **5.11 ms** at 5 validators | Abstract, 4.2.4, Table 4.4 | **5.14 +/- 0.05 ms** | +0.5 % |
| **89.98 ms** at 50 validators | Abstract, 4.2.4, Table 4.4 | 89.95 +/- 0.56 ms | -0.0 % |
| **24.20 ms** at 20 validators | 4.2.4, Table 4.4 | **24.41 +/- 0.12 ms** | +0.9 % |
| **89.8 %** faster than PoTE at 5 validators | Abstract, 4.2.4, Table 4.4 | **89.7 +/- 0.1 %** | -0.1 % |
| 47.55 ms / 32.1 % (Table 4.4 average) | Table 4.4 | 47.54 +/- 0.30 ms / 32.1 +/- 0.4 % | unchanged (it averages 5 and 50 validators only) |
| 17.6-fold, n^1.25 | 4.2.4, 5.3 | 17.52 +/- 0.15-fold, n^1.243 | unchanged |
| range 9.48-55.57 ms at 20 validators | 4.2.4 | 5.28 +/- 2.88 to 57.00 +/- 0.69 ms | **CHANGED** (minimum) |
| 24.2 ms mesh / 20.7 star / 32.1 ring | 4.1.1 | 24.38 +/- 0.03 / 20.72 / 32.15 | unchanged |
| mesh costs 3.5 ms vs star | 4.1.1 | 3.66 +/- 0.03 ms | **CHANGED +4.5 %** (say "about 3.7 ms") |
| **37.6 %** ECDSA TPS advantage (<= 200 tx) | Abstract, Table 4.6 | **31.5 +/- 0.5 %**, measurable only at 10-25 tx | **CHANGED** (see D) |
| **27.2 %** Falcon ahead at 500 tx | Abstract, 4.2.5, Table 4.6 | **not measurable: Falcon cannot send blocks of 50 tx or more** | **CHANGED** (see D) |
| parity at 250 tx | 4.2.5 | not measurable | **CHANGED** (see D) |
| 71.5 % higher Falcon finality | 4.2.5 | 77.5 +/- 0.4 % (10-25 tx) | **CHANGED** |
| 114.5 TPS under quantum attack | Table 4.6 | **4.70 +/- 0.15 committed tx/s** | **CHANGED** (see A) |
| ECDSA 130-140 / Falcon 115 TPS before the attack | 4.3.2 | 4.61 +/- 0.16 / 4.61 +/- 0.16 committed tx/s | **CHANGED** (see A) |
| **52.7 %** max compression saving; 10.6 pp | Abstract, 4.2.6-4.2.8 | identical: a model output, not simulated | unchanged, but must be relabelled (see B) |
| **95.5 %** Byzantine success ratio | Abstract, 4.3.1 | **94.62 +/- 1.38 %** of the 199 rounds run (94.15 % on the old /200 basis) | -0.9 % |
| **99.0 %** fault-free success ratio | Abstract, 4.3.1 | **100.0 %** of 199 rounds (99.5 % on the /200 basis) | +1.0 % |
| 198 / 191 committed blocks | 4.3.1 | 199.0 / 188.3 +/- 2.8 | 191 -> 188.3 (-1.4 %) |
| **7** rounds lost | 4.3.1 | **10.7 +/- 2.8** | **CHANGED +53 %** |
| expected 200 x 6/20 x 0.15 = 9 | 4.3.1 | 199 x 6/20 x 0.15 = 8.96; observed 10.7 +/- 2.8 is consistent | wording only |
| 24.25 vs 24.18 ms finality (0.3 %) | 4.3.1 | 24.40 vs 24.41 ms (-0.01 +/- 0.16 %) | conclusion holds ("no measurable change") |
| 762.1 vs 762.0 TPS | 4.3.1 | 744.4 vs 744.2 | **CHANGED -2.3 %** (signing-delay fix) |
| "no fork" | Abstract, 4.3.1 | 0 forked heights in all runs | **now actually checked**. The old code forked silently (1 height on seed 1, 158-179 on seeds 2-5), so the old "no fork" was not established |

### Why Table 4.1 moved, and why Table 4.2 did not
- **What moved.** Latency (Table 4.2) is reproduced within 0.2 %, which confirms the
  configuration matches. TPS moved because of two effects that can't be separated:
  1. **The signing-delay fix.** On current code it lowers TPS by about 2-3 % on
     average, and more on the early rows of each run.
  2. **The code version.** The thesis CSV came from the July code (commit
     cecb22726), whose TPS column may have used a different formula. The current
     source isn't in git (`scratch/` is ignored), so the old formula can't be
     recovered.
- **Small blocks are the most affected.** The largest changes (-28 % to -32 %) are at
  11-13 tx, the rows that were out of line in the old table (819 at 11 tx against 592
  at 10).
- **The new series is still non-monotonic at 5-6 tx** (see C).

## Text claims that must change (not only numbers)

| Thesis text | Problem | Suggested direction |
|---|---|---|
| "Falcon-512 exceeds ECDSA by 27.2 % at 500 transactions ... network-bound regime" (Abstract, 4.2.5, Table 4.6) | Not reproducible: Falcon blocks of 50 tx or more exceed the UDP datagram limit (D) | Remove the crossover claim, or re-model large blocks first |
| "load-dependent crossover", "regime-dependent penalty" (4.2.5) | Same | Same |
| "ECDSA ... about 130-140 TPS ... Falcon ... 115 TPS" (4.3.2); "avg. 114.5 TPS" (Table 4.6) | Hard-coded figure values (A) | Use 4.6 committed tx/s, or per-block TPS about 744 (Falcon) and 1,054 (ECDSA), and name the unit |
| "Zstd achieves a peak saving of 52.7 % ... results confirm" (4.2.6-4.2.8, Abstract) | Model projection, not measured (B) | Label as projected from Eq. 3.56 with the literature constants |
| "committed 95.5 % ... against 99.0 % fault-free, a loss of seven rounds" (Abstract, 4.3.1) | Single seed, /200, and an old run with forks | 94.6 +/- 1.4 % vs 100 % of 199 rounds; 10.7 +/- 2.8 rounds lost (10 seeds) |
| "ledger height rose strictly and contiguously ... no fork" (4.3.1) | The old code could not detect forks and did fork | Holds after the fixes, now verified by a hash comparison across all nodes |
| "all three topologies sustained about 99 blocks over 100 rounds" (4.1.1) | 300 s runs 99 rounds, not 100 | "99 blocks in 99 rounds" |
| "values are single-run point estimates" (4.2.5) | Now 10 seeds | Quote mean +/- sd |

## Read this first: four findings that need your decision

These aren't number changes. They affect what the thesis can claim, so the
corresponding text has to be rewritten, not just re-numbered.

### A. Figure 4.11 (quantum attack): the thesis values are not simulation output
- **What the thesis says.** "ECDSA about 130-140 TPS, Falcon about 115 TPS" (Section
  4.3.2), and "Sustained (avg. 114.5 TPS)" (Table 4.6).
- **Where those values come from.** They are the hard-coded arrays in the
  commented-out plotting code in `plot-results.py` (`tps_falcon = [115, 118, 114,
  ...]` averages exactly 115.0; `tps_ecdsa = [130, 135, 132, 140, 138, 0, ...]`).
- **What the simulator produces.** The committed simulator output
  (`csv_2/qa_*.csv`) and the new runs both give **about 4.6 committed tx/s**. That is
  15 tx per 3 s round, with f = 6 Byzantine primaries costing a few rounds.
- **What still holds.** The qualitative result is unchanged: ECDSA commits nothing
  after the attack and Falcon carries on unchanged.
- **What has to change.** The quoted numbers must be replaced with simulated ones,
  and the TPS unit used in this figure explained (see C).

### B. Sections 4.2.6 to 4.2.8 (compression, storage, bandwidth): model values, not measurements
- **The values involved.** 23.7 % at 10k tx, 52.7 % at 100k, CR 0.763 -> 0.473,
  52.3 % at 80k, 319 MB, 79.1 MB and 47.5 GB.
- **Where they come from.** They are outputs of the formula
  `saving(S) = 52.74 x (1 - exp(-S / 16807))` in `plot-results.py`. Its constants
  come from lzbench (65.36 % x a 0.8069 "Falcon scale") and from a fit to the
  PQ-DPoL paper's Figure 2. For example, 52.74 x (1 - e^(-10000/16807)) = 23.65.
- **Why re-running cannot change them.** No simulation produces these values, so the
  regenerated Figures 4.7 to 4.9 are identical to the originals.
- **Wording.** The thesis presents them as evaluated results ("Zstd achieves a peak
  saving of 52.7 %"). They should be labelled as a projection from a fitted model.
- **What the simulator actually measures.** Zstd on simulated 3-19 tx blocks saves
  **about 47-48 % already at 15 tx** (last table). That is mostly the
  hex-encoded pseudo-random surrogate signatures: hex uses 4 bits of every 8,
  so roughly half of the encoding is redundant. It is **not** evidence about real
  Falcon signatures, which are close to incompressible.

### C. TPS (Eq. 3.48) is a per-block rate, not the system's throughput
- **What Eq. 3.48 computes.** `tx / (finality + signing delay)` for each block, on
  each node. At 15 tx that is about 750 TPS.
- **What the system commits.** 15 tx every 3 s round, which is **5 tx/s** (the
  topology table's "eff. tx/s" column).
- **Why this matters.** The 654.28 TPS headline is therefore "how fast one block
  settles, expressed per second", not sustained throughput. The thesis should say so
  explicitly, because the two differ by a factor of about 120.
- **Why Table 4.1 is non-monotonic** (for example, 5 tx above 4 and 7 tx). The mean
  of per-row `tx / finality` is dominated by a few rows with very small finality.
  Finality is measured from when each node *received* the proposal, and some nodes
  receive it after the Commit quorum has already formed. At 5-6 tx about 100 rows
  have finality under 2 ms, with per-row TPS above 4,000. `tx / (mean finality + d)`
  or the median is monotonic. The metric was not changed; it is your decision.

### D. Table 4.5 (Falcon vs ECDSA): large Falcon blocks cannot be sent
- **The cause.** At tau = 3 s about 300 gossip transactions reach the primary per
  round. Each one carries a 1.4 KB hex-encoded Falcon signature. A Falcon block with
  more than about 45 of them exceeds the **65,507-byte UDP datagram limit**, so the
  Pre-Prepare is never broadcast.
- **The effect.** From 50 tx up, Falcon commits 0 or 1 block in 99 rounds (BLOCKED in
  the table).
- **The old data shows the same problem.** In `csv/falcon_actual.csv` the 500-tx run
  has only 254 rows, against about 1,974 for the others. The 50- and 100-tx entries
  hold two appended runs. So the thesis's **"Falcon exceeds ECDSA by 27.2 % at 500
  tx"** crossover (Abstract, 4.2.5, Table 4.6) is not supported by the simulator.
- **A second issue, separate from the UDP limit.** Kafka padding transactions carry
  no Falcon signature (`KAFKA_PRE_VALIDATED`). At large tx counts most of a "Falcon
  block" is therefore unsigned, while replicas are still charged a verification delay
  for every transaction.
- **What it would take to measure Table 4.5 above about 45 tx.** The model needs
  either application-level fragmentation of the Pre-Prepare, or a transport without
  the datagram limit. That is a modelling decision for you.

## Method

1. **One run = one seed** (`--RngRun=1..10`). Mean +/- sample sd is taken over the 10
   seeds. The thesis values came from one run each.
2. **Configurations** reproduce the runs behind each thesis number (see "Sources").
3. **Two methodological corrections:**
   - The Byzantine success ratio is divided by the **199 rounds actually run**, not
     200. The old-method value is shown alongside for comparison.
   - Table 4.5 summaries leave out BLOCKED sizes.
4. **The Table 4.4 "Average" row** in the thesis is the mean of the 5- and
   50-validator points only: (5.11 + 89.98) / 2 = 47.545, against PoTE (50 + 90) / 2
   = 70. It is reproduced on that basis. The mean of all four thesis values is
   32.72 ms.

## Sources of the old values

| Thesis item | Source of the old value | Configuration re-run |
|---|---|---|
| 4.1.1 / Fig 4.1 | `topo_*.csv` | 15 tx, tau 3 s, 300 s, clearMempool=false, fault-free |
| Tables 4.1-4.3 / Figs 4.2-4.4 | `pq_dpol_baseline.csv` **at commit cecb22726**; the current file is a later 12-column run with clearMempool=false | 3-19 tx, tau 3 s, 300 s, clearMempool=true, fault-free (99 blocks per run, as in that file) |
| Table 4.4 / Fig 4.5 | `pote_tx15.csv` | 5/10/20/50 nodes, 15 tx, tau 2 s, 60 s, fault-free |
| Table 4.5 / Fig 4.6 | `csv/falcon_actual.csv`, `csv/ecdsa_baseline.csv` | 10-500 tx, tau 3 s, 300 s, fault-free |
| Latency vs load | `csv/latency_vs_load.csv` | 50-1000 tx, tau 0.5 s, 60 s, fault-free |
| 4.3.1 / Fig 4.10 | `byz_test.csv`, `byz_clean.csv` | 15 tx, tau 3 s, 600 s, clearMempool=false |
| 4.3.2 / Fig 4.11 | thesis text (see A); `csv_2/qa_*.csv` | 15 tx, tau 3 s, 300 s, attack at 150 s, f = 6 |
| 4.2.6-4.2.8 / Figs 4.7-4.9 | formula in `plot-results.py` (see B) | not re-runnable |

## Where the headline numbers appear in the thesis

| Number | Abstract | Chapter 4 | Chapter 5 |
|---|---|---|---|
| 654.28 TPS, 112.04, 463.2 % | yes | 4.2.1, Table 4.1 (483.9 % in its note) | 5.2 (654.28), 5.3 (ii) |
| 5.11 ms, 89.98 ms, 89.8 % | yes | 4.2.4, Table 4.4 | - |
| 17.6-fold, n^1.25 | - | 4.2.4 | 5.3 (ii) |
| 37.6 %, 27.2 % | yes | 4.2.5, Table 4.6 | - |
| 52.7 %, 10.6 pp | yes | 4.2.6-4.2.8 | 5.2 (qualitative) |
| 95.5 %, 99.0 %, no fork | yes | 4.3.1 | - |
| 24.20 ms / 24.2 ms | - | 4.1.1, 4.2.4, Table 4.4 | - |
| 114.5 TPS | - | Table 4.6 | - |
| 2,719.21 ms | - | 4.2.2, Table 4.2 | - |

## Full tables (10 seeds)

### Section 4.1.1 / Figure 4.1: Topology (15 tx, tau = 3 s, 300 s, fault-free)

Old values: thesis text; TPS from the committed topo_*.csv (the figure).

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| star mean finality (ms) | 20.7 | 20.72 +/- 0.00 | +0.1% |
| star mean TPS (all rows) | 862.9 | 836.4 +/- 0.1 | **CHANGED -3.1%** |
| star committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh mean finality (ms) | 24.2 | 24.38 +/- 0.03 | +0.7% |
| mesh mean TPS (all rows) | 771.6 | 745.3 +/- 2.7 | **CHANGED -3.4%** |
| mesh committed blocks (of 99 rounds run) | 98 | 99.0 +/- 0.0 | +1.0% |
| ring mean finality (ms) | 32.1 | 32.15 +/- 0.00 | +0.2% |
| ring mean TPS (all rows) | 459.4 | 454.1 +/- 0.1 | -1.1% |
| ring committed blocks (of 99 rounds run) | 99 | 99.0 +/- 0.0 | +0.0% |
| mesh - star finality gap (ms) | 3.5 | 3.66 +/- 0.03 | **CHANGED +4.5%** |

### Table 4.1 / Figure 4.2: TPS vs PQ-DPoL (3-19 tx, tau = 3 s, 300 s, fault-free)

PQ-DPoL values are published (Kim et al., 2024) and fixed. Improvement % = (ours - PQ-DPoL) / PQ-DPoL.

| Tx | Old TPS | New TPS mean +/- sd | Change | Old improvement % | New improvement % | Committed blocks (of 99) |
|---|---|---|---|---|---|---|
| 3 | 220.19 | 193.98 +/- 4.96 | **CHANGED -11.9%** | 250.3 | 208.6 +/- 7.9 | 99.0 +/- 0.0 |
| 4 | 288.16 | 254.01 +/- 6.69 | **CHANGED -11.9%** | 289.8 | 243.6 +/- 9.1 | 99.0 +/- 0.0 |
| 5 | 342.47 | 431.05 +/- 12.70 | **CHANGED +25.9%** | 306.8 | 412.1 +/- 15.1 | 99.0 +/- 0.0 |
| 6 | 414.94 | 474.47 +/- 23.43 | **CHANGED +14.3%** | 365.8 | 432.6 +/- 26.3 | 99.0 +/- 0.0 |
| 7 | 462.81 | 408.78 +/- 12.07 | **CHANGED -11.7%** | 392.1 | 334.7 +/- 12.8 | 99.0 +/- 0.0 |
| 8 | 479.48 | 442.11 +/- 2.54 | **CHANGED -7.8%** | 351.8 | 316.6 +/- 2.4 | 99.0 +/- 0.0 |
| 9 | 530.68 | 491.24 +/- 2.89 | **CHANGED -7.4%** | 378.5 | 343.0 +/- 2.6 | 99.0 +/- 0.0 |
| 10 | 592.36 | 537.95 +/- 3.56 | **CHANGED -9.2%** | 433.1 | 384.2 +/- 3.2 | 99.0 +/- 0.0 |
| 11 | 819.02 | 585.26 +/- 2.18 | **CHANGED -28.5%** | 608.8 | 406.5 +/- 1.9 | 99.0 +/- 0.0 |
| 12 | 856.33 | 622.87 +/- 3.05 | **CHANGED -27.3%** | 579.3 | 394.1 +/- 2.4 | 99.0 +/- 0.0 |
| 13 | 971.27 | 663.93 +/- 2.77 | **CHANGED -31.6%** | 686.9 | 437.9 +/- 2.2 | 99.0 +/- 0.0 |
| 14 | 907.59 | 700.64 +/- 3.13 | **CHANGED -22.8%** | 621.2 | 456.7 +/- 2.5 | 99.0 +/- 0.0 |
| 15 | 796.59 | 742.80 +/- 1.35 | **CHANGED -6.8%** | 471.5 | 432.9 +/- 1.0 | 99.0 +/- 0.0 |
| 16 | 833.23 | 786.27 +/- 3.37 | **CHANGED -5.6%** | 522.4 | 487.3 +/- 2.5 | 99.0 +/- 0.0 |
| 17 | 832.06 | 821.93 +/- 4.71 | -1.2% | 513.4 | 505.9 +/- 3.5 | 99.0 +/- 0.0 |
| 18 | 869.59 | 854.73 +/- 3.30 | -1.7% | 537.7 | 526.8 +/- 2.4 | 99.0 +/- 0.0 |
| 19 | 906.04 | 893.70 +/- 4.89 | -1.4% | 564.9 | 555.9 +/- 3.6 | 99.0 +/- 0.0 |

### Table 4.1 averages (quoted in Abstract, 4.2.1, 5.2, 5.3)

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Average TPS, Falcon-PBFT-Kafka | 654.28 | 582.69 +/- 1.46 | **CHANGED -10.9%** |
| Average TPS, PQ-DPoL (published) | 112.04 | 112.04 +/- 0.00 | -0.0% |
| Average improvement, mean of per-row % (463.2%) | 463.2 | 404.7 +/- 1.5 | **CHANGED -12.6%** |
| Improvement from column averages (483.9%) | 483.9 | 420.1 +/- 1.3 | **CHANGED -13.2%** |
| Improvement at 3 tx (250.3%) | 250.3 | 208.6 +/- 7.9 | **CHANGED -16.7%** |
| TPS at 3 tx (220.19) | 220.19 | 193.98 +/- 4.96 | **CHANGED -11.9%** |
| TPS at 19 tx (906.04) | 906.04 | 893.70 +/- 4.89 | -1.4% |
| Maximum per-row improvement (old: 686.9% at 13 tx) | 686.9 at 13 | 555.9 at 19 tx | **CHANGED** |

### Table 4.2 / Figure 4.3: Transaction latency (3-19 tx)

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| latency at 3 tx (ms) | 2911.28 | 2915.47 +/- 4.77 | +0.1% |
| latency at 4 tx (ms) | 2888.96 | 2892.08 +/- 4.27 | +0.1% |
| latency at 5 tx (ms) | 2865.21 | 2866.86 +/- 4.30 | +0.1% |
| latency at 6 tx (ms) | 2840.55 | 2843.11 +/- 4.61 | +0.1% |
| latency at 7 tx (ms) | 2818.85 | 2819.15 +/- 4.56 | +0.0% |
| latency at 8 tx (ms) | 2795.01 | 2795.63 +/- 4.90 | +0.0% |
| latency at 9 tx (ms) | 2769.49 | 2771.16 +/- 5.35 | +0.1% |
| latency at 10 tx (ms) | 2744.59 | 2746.64 +/- 5.65 | +0.1% |
| latency at 11 tx (ms) | 2719.00 | 2722.33 +/- 5.97 | +0.1% |
| latency at 12 tx (ms) | 2694.00 | 2698.04 +/- 6.37 | +0.2% |
| latency at 13 tx (ms) | 2669.80 | 2674.35 +/- 6.64 | +0.2% |
| latency at 14 tx (ms) | 2645.31 | 2649.70 +/- 7.08 | +0.2% |
| latency at 15 tx (ms) | 2621.46 | 2625.20 +/- 7.55 | +0.1% |
| latency at 16 tx (ms) | 2597.01 | 2600.75 +/- 8.09 | +0.1% |
| latency at 17 tx (ms) | 2573.08 | 2576.47 +/- 8.43 | +0.1% |
| latency at 18 tx (ms) | 2548.81 | 2552.76 +/- 8.66 | +0.2% |
| latency at 19 tx (ms) | 2524.18 | 2528.37 +/- 8.90 | +0.2% |
| Average latency (ms) | 2719.21 | 2722.24 +/- 5.97 | +0.1% |

### Table 4.3 / Figure 4.4: Energy per block (Eq. 3.57; deterministic)

Energy is computed by formula (5 uWh x Ntx + 1 uWh x 19 peers); the re-run only confirms the CSV matches.

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| energy per block at 3 tx (uWh) | 34 | 34.00 +/- 0.00 | +0.0% |
| energy per block at 10 tx (uWh) | 69 | 69.00 +/- 0.00 | +0.0% |
| energy per block at 15 tx (uWh) | 94 | 94.00 +/- 0.00 | +0.0% |
| energy per block at 19 tx (uWh) | 114 | 114.00 +/- 0.00 | +0.0% |
| Average energy per block (uWh) | 74.00 | 74.00 +/- 0.00 | +0.0% |

### Table 4.4 / Figure 4.5: Finality vs validators (15 tx, tau = 2.0 s, 60 s, fault-free)

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| finality, 5 validators (ms) | 5.11 | 5.14 +/- 0.05 | +0.5% |
| committed blocks, 5 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 10 validators (ms) | 11.59 | 11.68 +/- 0.08 | +0.8% |
| committed blocks, 10 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 20 validators (ms) | 24.20 | 24.41 +/- 0.12 | +0.9% |
| committed blocks, 20 validators (of 29 rounds run) | - | 29.0 +/- 0.0 |  |
| finality, 50 validators (ms) | 89.98 | 89.95 +/- 0.56 | -0.0% |
| committed blocks, 50 validators (of 29 rounds run) | - | 28.8 +/- 0.4 |  |
| Improvement vs PoTE at 5 validators, (50 - x)/50 (%) | 89.8 | 89.7 +/- 0.1 | -0.1% |
| Improvement vs PoTE at 50 validators, (90 - x)/90 (%) | 0.0 | 0.1 +/- 0.6 | **CHANGED** |
| Table 'Average' = mean of 5 and 50 validators (ms) | 47.55 | 47.54 +/- 0.30 | -0.0% |
| Improvement vs PoTE average 70 ms, same two points (%) | 32.1 | 32.1 +/- 0.4 | -0.1% |
| For reference: mean of all four finality values (ms) (thesis values give 32.72) | 32.72 | 32.80 +/- 0.14 | +0.2% |
| Finality growth 5 -> 50 validators (x-fold) | 17.6 | 17.52 +/- 0.15 | -0.5% |
| Scaling exponent b in finality ~ n^b, log(f50/f5)/log(10) | 1.25 | 1.243 +/- 0.004 | -0.5% |
| Finality range at 20 validators: minimum row (ms) | 9.48 | 5.28 +/- 2.88 | **CHANGED -44.3%** |
| Finality range at 20 validators: maximum row (ms) | 55.57 | 57.00 +/- 0.69 | **CHANGED +2.6%** |

### Table 4.5 / Figure 4.6: Falcon-512 vs ECDSA (tau = 3 s, 300 s, fault-free)

Committed blocks are out of 99 rounds run. **BLOCKED** = fewer than half the rounds committed: at tau = 3 s about 300 gossip transactions, each carrying a 1.4 KB Falcon signature, reach the primary per round, so a Falcon block with more than about 45 of them exceeds the 65,507-byte UDP datagram limit and cannot be broadcast. Such a configuration measures a failure, not a throughput; it is left out of the averages below and of the regenerated Figure 4.6.

| Tx | Falcon blocks | ECDSA blocks | Falcon TPS old / new | ECDSA TPS old / new | dTPS % old / new | Falcon lat ms old / new | ECDSA lat ms old / new | Falcon fin ms old / new | ECDSA fin ms old / new |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1034 / 538.0 +/- 3.6 CHANGED -48.0% | 1131 / 753.2 +/- 9.6 CHANGED -33.4% | -8.5 / -28.6 +/- 0.8 | 2741 / 2746.6 +/- 5.6 | 2733 / 2735.8 +/- 5.4 | 15.68 / 22.06 +/- 0.08 CHANGED +40.7% | 10.89 / 13.24 +/- 0.06 CHANGED +21.6% |
| 15 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 797 / 742.8 +/- 1.3 CHANGED -6.8% | 1149 / 1056.4 +/- 11.3 CHANGED -8.1% | -30.6 / -29.7 +/- 0.7 | 2622 / 2625.2 +/- 7.6 | 2609 / 2612.4 +/- 7.4 | 19.62 / 24.48 +/- 0.04 CHANGED +24.7% | 12.8 / 14.03 +/- 0.08 CHANGED +9.6% |
| 25 | 99.0 +/- 0.0 | 99.0 +/- 0.0 | 1077 / 1053.5 +/- 2.8 CHANGED -2.2% | 1755 / 1650.6 +/- 22.0 CHANGED -5.9% | -38.6 / -36.2 +/- 0.9 | 2377 / 2382.6 +/- 9.3 | 2359 / 2364.7 +/- 9.1 | 24.22 / 28.84 +/- 0.05 CHANGED +19.1% | 13.6 / 15.07 +/- 0.05 CHANGED +10.8% |
| 50 | 2.2 +/- 1.2 | 99.0 +/- 0.0 | 3769 / BLOCKED | 4049 / 3359.5 +/- 76.1 CHANGED -17.0% | -6.9 / BLOCKED | 1757 / BLOCKED | 1740 / 1743.9 +/- 11.0 | 27.73 / BLOCKED | 15.05 / 17.74 +/- 0.09 CHANGED +17.9% |
| 75 | 1.5 +/- 0.7 | 99.0 +/- 0.0 | 1890 / BLOCKED | 4719 / 3503.8 +/- 13.2 CHANGED -25.8% | -60.0 / BLOCKED | 1241 / BLOCKED | 1211 / 1217.2 +/- 10.7 | 35.97 / BLOCKED | 16.81 / 20.97 +/- 0.05 CHANGED +24.8% |
| 100 | 1.1 +/- 0.6 | 99.0 +/- 0.0 | 7231 / BLOCKED | 11617 / 4102.4 +/- 11.4 CHANGED -64.7% | -37.8 / BLOCKED | 935 / BLOCKED | 912 / 922.3 +/- 8.1 | 32.41 / BLOCKED | 16.93 / 23.02 +/- 0.06 CHANGED +36.0% |
| 150 | 0.6 +/- 0.5 | 99.0 +/- 0.0 | 2309 / BLOCKED | 5508 / 5129.3 +/- 8.5 CHANGED -6.9% | -58.1 / BLOCKED | 673 / BLOCKED | 626 / 629.2 +/- 5.4 | 47.92 / BLOCKED | 23.78 / 25.88 +/- 0.05 CHANGED +8.8% |
| 200 | 0.5 +/- 0.5 | 99.0 +/- 0.0 | 2457 / BLOCKED | 6187 / 5834.1 +/- 7.7 CHANGED -5.7% | -60.3 / BLOCKED | 542 / BLOCKED | 484 / 486.1 +/- 4.1 | 55.77 / BLOCKED | 27.31 / 28.94 +/- 0.04 CHANGED +6.0% |
| 250 | 0.5 +/- 0.5 | 99.0 +/- 0.0 | 29536 / BLOCKED | 29243 / 6398.5 +/- 6.6 CHANGED -78.1% | 1.0 / BLOCKED | 383 / BLOCKED | 377 / 401.6 +/- 3.2 CHANGED +6.5% | 26.05 / BLOCKED | 20.13 / 31.60 +/- 0.04 CHANGED +57.0% |
| 500 | 0.0 +/- 0.0 | 99.0 +/- 0.0 | 70684 / BLOCKED | 55580 / 7947.9 +/- 4.8 CHANGED -85.7% | 27.2 / BLOCKED | 171 / BLOCKED | 202 / 248.2 +/- 1.6 CHANGED +22.9% | 26.7 / BLOCKED | 23.13 / 44.31 +/- 0.03 CHANGED +91.5% |

### Table 4.5 / 4.6 summary values (quoted in Abstract, 4.2.5, Table 4.6)

Computed over the sizes where both schemes commit: 10, 15, 25 tx. The old values used all sizes up to 200 (37.6 %) or all ten sizes (71.5 %).

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| Avg ECDSA TPS advantage, sizes <= 200 tx where measurable (old: 37.6%) | 37.6 | 31.5 +/- 0.5 | **CHANGED -16.3%** |
| Falcon vs ECDSA TPS at 500 tx (old: +27.2%) | 27.2 | BLOCKED: Falcon cannot broadcast 500-tx blocks | **CHANGED** |
| Falcon vs ECDSA TPS at 250 tx (old: parity, +1.0%) | 1.0 | BLOCKED | **CHANGED** |
| Falcon finality higher than ECDSA, average over measurable sizes (old: 71.5%, all sizes) | 71.5 | 77.5 +/- 0.4 | **CHANGED +8.4%** |

### Latency vs load (Falcon, tau = 0.5 s, 60 s; not a numbered thesis table)

Old values from the committed csv/latency_vs_load.csv. Committed blocks are out of 117 rounds run.

At tau = 0.5 s only about 50 gossip (Falcon-signed) transactions reach the primary per round; the rest of each block is Kafka padding, which carries no Falcon signature, so blocks stay under the UDP limit up to about 500 tx. BLOCKED = fewer than half the rounds committed.

| Tx | Committed blocks | Latency ms old / new | Finality ms old / new |
|---|---|---|---|
| 50 | 117.0 +/- 0.0 | 64.43 / 87.60 +/- 1.63 **CHANGED +36.0%** | 12.72 / 27.95 +/- 0.15 **CHANGED +119.7%** |
| 100 | 117.0 +/- 0.0 | 40.7 / 81.11 +/- 0.84 **CHANGED +99.3%** | 15.04 / 36.28 +/- 0.10 **CHANGED +141.3%** |
| 250 | 117.0 +/- 0.0 | 29.92 / 120.78 +/- 0.36 **CHANGED +303.7%** | 19.66 / 60.85 +/- 0.07 **CHANGED +209.5%** |
| 500 | 116.7 +/- 0.5 | 27.82 / 205.71 +/- 0.19 **CHANGED +639.4%** | 22.69 / 100.79 +/- 0.06 **CHANGED +344.2%** |
| 1000 | 2.0 +/- 0.0 | 29.1 / BLOCKED | 26.53 / BLOCKED |

### Section 4.3.2 / Figure 4.11: Quantum attack (15 tx, tau = 3 s, attack at 150 s of 300 s, f = 6)

The figure plots the time series written by SampleMetrics(): committed tx per 30 s window / 30 s. **The thesis values (ECDSA 130-140, Falcon ~115 TPS) match the hard-coded arrays in the commented-out plotting code, not the committed simulation output** (csv_2/qa_*.csv: 4.5-5 tx/s).

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| ECDSA committed tx/s before attack (thesis: 130-140) | 135.00 | 4.61 +/- 0.16 | **CHANGED -96.6%** |
| ECDSA committed tx/s after attack (thesis: 0) | 0.00 | 0.00 +/- 0.00 |  |
| Falcon committed tx/s before attack (thesis: ~115) | 115.00 | 4.61 +/- 0.16 | **CHANGED -96.0%** |
| Falcon committed tx/s after attack (thesis: 110-115; Table 4.6: 114.5) | 114.50 | 4.70 +/- 0.15 | **CHANGED -95.9%** |
| For reference: Falcon per-block TPS (Eq. 3.48) before attack | - | 744.0 +/- 4.2 |  |
| For reference: Falcon per-block TPS (Eq. 3.48) after attack | - | 745.9 +/- 4.1 |  |
| For reference: ECDSA per-block TPS (Eq. 3.48) before attack | - | 1054.4 +/- 10.5 |  |
| ECDSA blocks committed after attack | 0 | 0.0 +/- 0.0 |  |

### Section 4.3.1 / Figure 4.10: Byzantine (15 tx, tau = 3 s, 600 s, clearMempool=false)

Ratios are now over the 199 rounds actually run (the thesis divided by 200). The thesis-method ratio over 200 is shown too, for comparison with the old values.

| Quantity | Old (thesis) | New mean +/- sd (10 seeds) | Change |
|---|---|---|---|
| fault-free: committed blocks | 198 | 199.0 +/- 0.0 | +0.5% |
| fault-free: success ratio, of 199 rounds run (%) | 99.0 | 100.00 +/- 0.00 | +1.0% |
| fault-free: success ratio, heights / 200 (old method) (%) | 99.0 | 99.50 +/- 0.00 | +0.5% |
| fault-free: mean finality, all rows (ms) | 24.18 | 24.41 +/- 0.02 | +0.9% |
| fault-free: mean TPS, all rows | 762.0 | 744.2 +/- 1.9 | **CHANGED -2.3%** |
| fault-free: forked heights | 0 | 0.0 +/- 0.0 |  |
| Byzantine: committed blocks | 191 | 188.3 +/- 2.8 | -1.4% |
| Byzantine: success ratio, of 199 rounds run (%) | 95.5 | 94.62 +/- 1.38 | -0.9% |
| Byzantine: success ratio, heights / 200 (old method) (%) | 95.5 | 94.15 +/- 1.38 | -1.4% |
| Byzantine: mean finality, all rows (ms) | 24.25 | 24.40 +/- 0.03 | +0.6% |
| Byzantine: mean TPS, all rows | 762.1 | 744.4 +/- 2.8 | **CHANGED -2.3%** |
| Byzantine: forked heights | 0 | 0.0 +/- 0.0 |  |
| Rounds lost to Byzantine primaries (fault-free - Byzantine) | 7 | 10.7 +/- 2.8 | **CHANGED +52.9%** |
| Finality difference Byzantine vs fault-free (%) | 0.3 | -0.01 +/- 0.16 | **CHANGED -103.9%** |
| Expected corrupted proposals, rounds x 6/20 x 0.15 | 200 x 6/20 x 0.15 = 9 | 199 x 6/20 x 0.15 = 8.96 | |
| With eligibility (K = 50): committed blocks | - | 192.3 +/- 1.4 |  |
| With eligibility (K = 50): success ratio, of 199 rounds (%) | - | 96.63 +/- 0.71 |  |
| With eligibility (K = 50): forked heights | - | 0.0 +/- 0.0 |  |

### For reference: Zstd compression actually measured on simulated blocks (3-19 tx)

| Tx | Raw block (bytes) | Measured CR | Measured saving % |
|---|---|---|---|
| 3 | 5619 +/- 0 | 0.534 +/- 0.000 | 46.6 +/- 0.0 |
| 10 | 15287 +/- 1 | 0.532 +/- 0.000 | 46.8 +/- 0.0 |
| 15 | 22192 +/- 1 | 0.516 +/- 0.000 | 48.4 +/- 0.0 |
| 19 | 27716 +/- 1 | 0.515 +/- 0.000 | 48.5 +/- 0.0 |

## Regenerated figures

Written to `thesis-results/figures/` (the old figures in `work-results/` and elsewhere are untouched):

- `fig_4_10_byzantine.png`
- `fig_4_11_quantum_attack.png`
- `fig_4_1_topology.png`
- `fig_4_2_tps_vs_pqdpol.png`
- `fig_4_3_latency.png`
- `fig_4_4_energy.png`
- `fig_4_5_finality_vs_validators.png`
- `fig_4_6_signature_overhead.png`
- `fig_4_7_compression_projected.png`
- `fig_4_8_storage_projected.png`
- `fig_4_9_bandwidth_projected.png`
- `fig_latency_vs_load.png`

Notes on the figures:
- **Seed pooling.** Seeds are pooled into one CSV per experiment, so each plotted
  point is the mean over 10 seeds. The tables above give the sd.
- **Figure 4.6** shows only the sizes where both schemes commit (10, 15, 25 tx).
- **Figure 4.10.** The left panel is seed 1. The right panel is mean +/- sd over 10
  seeds, out of the 199 rounds run.
- **Figures 4.7-4.9** are redrawn from the model and are identical to the originals.
- **Figure 4.5** has its title corrected from "Tx=1000" to "Tx=15, tau=2.0 s".
