# Eligibility-filtered primary selection: results (revision 2)

**Setup.** 20 nodes, f = 6 (Byzantine nodes 0..5), tau = 3.0 s, 15 tx/block, 600 s
(199 rounds run), mesh, `--clearMempool=false`. This is the same configuration as the
existing `byz_test` / `byz_clean` runs.

Eligibility defaults are W=50, theta=0.5, w1=1, w2=3, w3=1, K=50, Lmin=0.6, alpha=0.5,
with the revised Eq. 3.28 (at most f nodes excluded). Seeds are `--RngRun=1..10`.

**Reproduce.** `./ns3 build qchain-simulator`, then
`scratch/qchain/run_eligibility.sh eligibility-results/runs 10`, then
`python3 scratch/qchain/analyze_eligibility.py eligibility-results/runs 10`.

**What changed since revision 1.** The simulator bugs are fixed: static ARP warm-up,
the previousHash linkage check, and the scheduled-primary check. Eq. 3.28 is revised.
Seeds go from 5 to 10, and there are two new attacker modes. Every revision-1 number
is superseded. The old runs are kept in `eligibility-results/_debug/`.

**Two measurement conventions.**
- *Node 19*: the honest logging node's per-round CSV (`rounds.csv`).
- *Thesis method*: what `plot-results.py` computes from the per-block CSV. It counts
  distinct heights, divides by 200 (`int(600/3)`), and averages finality and TPS over
  **all rows from all 20 nodes**.

The sd is the sample standard deviation over seeds. The agreement assertion (all
honest nodes hold the same E(r)) passed in all 100 runs.

## Changes to baseline numbers (thesis Section 4.3.1)

"Thesis" means the values computed by the thesis method from the existing
`byz_clean.csv` / `byz_test.csv` (seed 1, pre-fix code). "Corrected" means after the
bug fixes, with eligibility off.

| Value | Thesis (seed 1, old code) | Corrected, seed 1 | Corrected, seeds 1-10 |
|---|---|---|---|
| Fault-free committed blocks | 198 | 199 | 199.0 +/- 0.0 |
| Fault-free round success ratio (heights / 200) | 99.0 % | 99.5 % | 99.5 % +/- 0.0 |
| Byzantine committed blocks | 191 | 192 | 188.3 +/- 2.8 |
| Byzantine round success ratio (heights / 200) | 95.5 % | 96.0 % | 94.2 % +/- 1.4 |
| Rounds lost to Byzantine primaries (vs fault-free) | 7 | 7 | 10.7 +/- 2.8 |
| Fault-free mean finality, all rows (ms) | 24.18 | 24.40 | 24.41 +/- 0.02 |
| Byzantine mean finality, all rows (ms) | 24.25 | 24.39 | 24.40 +/- 0.03 |
| Fault-free mean TPS, all rows | 762.04 | 753.2 | 755.0 +/- 2.9 |
| Byzantine mean TPS, all rows | 762.07 | 759.5 | 755.0 +/- 3.0 |
| Fault-free mean total latency, all rows (s) | 296.85 | 295.4 | 295.4 +/- 0.0 |
| Byzantine mean total latency, all rows (s) | 299.87 | 298.3 | 295.8 +/- 3.5 |
| Forked heights, fault-free | 1 (measured by re-running the unfixed code) | 0 | 0 |

Notes on this table:
1. **Fault-free can never reach 100 % by the thesis method.** The simulation runs 199
   rounds, because round r starts at 1 + 3r < 600, but `plot-results.py` divides by
   200. On the 199 rounds actually run, fault-free is 100.0 % and Byzantine is
   94.6 % +/- 1.4.
2. **Seed 1 is a favourable seed.** It loses 7 rounds, but the 10-seed mean is
   10.7 +/- 2.8. That is the number to quote. The expected value is 59 Byzantine-primary
   rounds x 0.15 = 8.9.
3. **Finality "all rows" (~24 ms) is about 1.8x node 19's value (~14 ms).** Each node
   measures from the moment it *received* the proposal, and the primary measures from
   when it sent it. So the per-row finality differs by node.
4. **Other thesis results came from the pre-fix code and have not been re-run.** These
   are the topology comparison, the PQ-DPoL tx sweep, PoTE node scaling, latency vs
   load, compression, and the quantum-attack time series. Their first rounds were
   exposed to the ARP warm-up loss, and on unlucky seeds to the silent fork. They
   should be re-run before they are quoted. Every one of them used the default seed 1;
   on seed 1 the artefact cost exactly one round, so the shift is probably small, but
   it is unmeasured.

## (d) Corrected baseline for Section 4.3.1 (eligibility OFF, bugs fixed), seeds 1-10

| Metric | Fault-free | Byzantine (f=6, tamper) |
|---|---|---|
| Committed blocks (distinct heights) | 199.0 +/- 0.0 | 188.3 +/- 2.8 |
| Round success ratio, heights / 200 (thesis method) | 0.995 +/- 0.000 | 0.942 +/- 0.014 |
| Committed ratio, of 199 rounds actually run | 1.000 +/- 0.000 | 0.946 +/- 0.014 |
| Rounds lost (of 199) | 0.0 +/- 0.0 | 10.7 +/- 2.8 |
| Mean finality, all rows (ms) (thesis method) | 24.41 +/- 0.02 | 24.40 +/- 0.03 |
| Mean TPS, all rows (thesis method) | 755.0 +/- 2.9 | 755.0 +/- 3.0 |
| Mean total latency, all rows (s) | 295.4 +/- 0.0 | 295.8 +/- 3.5 |
| Mean finality, node 19 (ms) | 13.73 +/- 0.05 | 13.88 +/- 0.09 |
| Mean TPS, node 19 | 1011.2 +/- 12.6 | 1008.8 +/- 12.5 |
| Forked heights | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Linkage (previousHash) rejections | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Out-of-turn Pre-Prepares rejected | 0.0 +/- 0.0 | 0.0 +/- 0.0 |

Seed 1 alone (the seed the thesis used):

| Metric | Fault-free | Byzantine |
|---|---|---|
| Committed blocks (distinct heights) | 199.0 | 192.0 |
| Round success ratio, heights / 200 (thesis method) | 0.995 | 0.960 |
| Committed ratio, of 199 rounds actually run | 1.000 | 0.965 |
| Rounds lost (of 199) | 0.0 | 7.0 |
| Mean finality, all rows (ms) (thesis method) | 24.40 | 24.39 |
| Mean TPS, all rows (thesis method) | 753.2 | 759.5 |
| Mean total latency, all rows (s) | 295.4 | 298.3 |
| Mean finality, node 19 (ms) | 13.79 | 13.75 |
| Mean TPS, node 19 | 994.3 | 1037.9 |
| Forked heights | 0.0 | 0.0 |
| Linkage (previousHash) rejections | 0.0 | 0.0 |
| Out-of-turn Pre-Prepares rejected | 0.0 | 0.0 |

## (a) Fault-free check, seeds 1-10

| Seed | Lost OFF | Lost ON | Forks OFF/ON | Primary sequence identical | rounds.csv & blocks.csv identical |
|---|---|---|---|---|---|
| 1 | 0 | 0 | 0/0 | yes | yes |
| 2 | 0 | 0 | 0/0 | yes | yes |
| 3 | 0 | 0 | 0/0 | yes | yes |
| 4 | 0 | 0 | 0/0 | yes | yes |
| 5 | 0 | 0 | 0/0 | yes | yes |
| 6 | 0 | 0 | 0/0 | yes | yes |
| 7 | 0 | 0 | 0/0 | yes | yes |
| 8 | 0 | 0 | 0/0 | yes | yes |
| 9 | 0 | 0 | 0/0 | yes | yes |
| 10 | 0 | 0 | 0/0 | yes | yes |

Result: Eq. 3.24 reduces to Eq. 3.9 when nobody is flagged. For all ten seeds the
per-round CSV (which includes the primary of every round) and the per-block CSV are
byte-identical with eligibility on and off.

## (b)/(c) Tampering Byzantine primaries (6 nodes), seeds 1-10, mean +/- sd

| Metric | Eligibility OFF | ON, K=20 | ON, K=50 | ON, K=100 |
|---|---|---|---|---|
| Rounds lost (of 199) | 10.7 +/- 2.8 | 6.8 +/- 1.5 | 6.7 +/- 1.4 | 5.7 +/- 1.3 |
|   of which invalid proposal | 10.7 +/- 2.8 | 6.8 +/- 1.5 | 6.7 +/- 1.4 | 5.7 +/- 1.3 |
|   of which other cause | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Committed ratio | 0.946 +/- 0.014 | 0.966 +/- 0.008 | 0.966 +/- 0.007 | 0.971 +/- 0.007 |
| Mean finality, node 19 (ms) | 13.88 +/- 0.09 | 14.43 +/- 0.30 | 14.58 +/- 0.38 | 14.55 +/- 0.29 |
| Mean per-block TPS, node 19 | 1008.8 +/- 12.5 | 992.9 +/- 18.9 | 981.8 +/- 16.4 | 982.5 +/- 10.9 |
| Committed tx/s (15 x committed / 597 s) | 4.731 +/- 0.069 | 4.829 +/- 0.039 | 4.832 +/- 0.036 | 4.857 +/- 0.034 |
| Rounds with a Byzantine primary | 59.0 +/- 0.0 | 46.1 +/- 4.9 | 37.9 +/- 6.5 | 32.9 +/- 6.7 |
| Mean |E(r)| | 20.00 +/- 0.00 | 18.07 +/- 0.34 | 17.50 +/- 0.60 | 16.86 +/- 0.68 |
| Rounds with |E(r)| < 20 | 0.0 +/- 0.0 | 177.4 +/- 16.0 | 176.5 +/- 15.6 | 182.8 +/- 12.8 |
| Honest node-rounds excluded | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Forked heights | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |

### Per seed: rounds lost (invalid / other)

| Seed | Eligibility OFF | ON, K=20 | ON, K=50 | ON, K=100 |
|---|---|---|---|---|
| 1 | 7 (7 / 0) | 5 (5 / 0) | 6 (6 / 0) | 5 (5 / 0) |
| 2 | 9 (9 / 0) | 8 (8 / 0) | 6 (6 / 0) | 5 (5 / 0) |
| 3 | 8 (8 / 0) | 6 (6 / 0) | 6 (6 / 0) | 6 (6 / 0) |
| 4 | 10 (10 / 0) | 5 (5 / 0) | 6 (6 / 0) | 5 (5 / 0) |
| 5 | 10 (10 / 0) | 9 (9 / 0) | 8 (8 / 0) | 7 (7 / 0) |
| 6 | 15 (15 / 0) | 8 (8 / 0) | 8 (8 / 0) | 9 (9 / 0) |
| 7 | 14 (14 / 0) | 6 (6 / 0) | 4 (4 / 0) | 5 (5 / 0) |
| 8 | 11 (11 / 0) | 9 (9 / 0) | 9 (9 / 0) | 5 (5 / 0) |
| 9 | 9 (9 / 0) | 6 (6 / 0) | 7 (7 / 0) | 5 (5 / 0) |
| 10 | 14 (14 / 0) | 6 (6 / 0) | 7 (7 / 0) | 5 (5 / 0) |

### Paired difference ON - OFF (same seed), invalid-proposal losses

- ON, K=20: mean -3.90, sd 2.85, 95% CI approx [-5.94, -1.86] (t, df=9)
- ON, K=50: mean -4.00, sd 2.98, 95% CI approx [-6.13, -1.87] (t, df=9)
- ON, K=100: mean -5.00, sd 2.54, 95% CI approx [-6.82, -3.18] (t, df=9)

### Which node was excluded (node-rounds, summed over seeds)

- ON, K=20: node 0: 666, node 1: 525, node 2: 689, node 3: 802, node 4: 559, node 5: 602
- ON, K=50: node 0: 849, node 1: 784, node 2: 862, node 3: 926, node 4: 882, node 5: 677
- ON, K=100: node 0: 930, node 1: 911, node 2: 1082, node 3: 1125, node 4: 1140, node 5: 1057

### Why finality differs ON vs OFF: node-19 finality by primary id (fault-free OFF runs)

| Primary | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mean finality (ms) | 11.7 | 11.9 | 8.5 | 11.9 | 11.6 | 11.7 | 11.7 | 11.8 | 11.8 | 11.6 | 11.6 | 11.8 | 11.6 | 11.8 | 11.8 | 11.6 | 11.8 | 11.9 | 11.8 | 54.4 |

Mean over primaries 0-5: 11.20 ms; over primaries 6-19: 14.80 ms.

**Reading (b)/(c).**
- **Eligibility now has a clear, significant effect.** Lost rounds fall from
  10.7 +/- 2.8 to 6.7 +/- 1.4 at K=50 (-37 %). The paired 95 % CI is [-6.1, -1.9]
  rounds and excludes 0. The committed ratio rises from 0.946 to 0.966. Every lost
  round is now an invalid proposal: no other cause remains.
- **K now matters.** A longer exclusion keeps more Byzantine nodes out (mean |E(r)|
  18.1 / 17.5 / 16.9 for K = 20 / 50 / 100). Byzantine-primary rounds drop
  59 -> 46 / 38 / 33, and losses drop to 5.7 at K=100.
- **A node cannot be flagged before it misbehaves once.** Each Byzantine node must
  first tamper (probability 0.15 per turn as primary). The residual losses are
  mostly those first offences, plus repeat offences after an exclusion expires.
- **No honest node was ever excluded.**
- **Why finality rises about 0.6 ms and per-block TPS falls about 2 % with
  eligibility on: this is a measurement artefact, not a slowdown.** Node 19 measures
  about 54 ms when it is primary itself, against about 11.7 ms otherwise (see the
  by-primary table: as primary it times from sending, and it also waits for its own
  full broadcast). With 6 nodes excluded, |E(r)| is about 17.5, so node 19 is primary
  in about 1/17.5 of rounds instead of 1/20. That raises its mean. The thesis-method
  figures average over all nodes and are less sensitive to this.

## (e) Other attacker modes (K=50), seeds 1-10, mean +/- sd

| Metric | Withhold, OFF | Withhold, ON | Equivocate, OFF | Equivocate, ON |
|---|---|---|---|---|
| Rounds lost (of 199) | 10.7 +/- 2.8 | 6.7 +/- 1.4 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
|   of which missed proposal (M) | 10.7 +/- 2.8 | 6.7 +/- 1.4 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Rounds with invalid proposal (I) | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Rounds with missed proposal (M) | 10.7 +/- 2.8 | 6.7 +/- 1.4 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Rounds with a conflicting voter (C) | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 120.3 +/- 5.4 | 122.1 +/- 4.0 |
| Committed ratio | 0.946 +/- 0.014 | 0.966 +/- 0.007 | 1.000 +/- 0.000 | 1.000 +/- 0.000 |
| Mean finality, node 19 (ms) | 13.93 +/- 0.09 | 14.58 +/- 0.39 | 13.84 +/- 0.08 | 14.80 +/- 0.10 |
| Mean per-block TPS, node 19 | 999.0 +/- 12.7 | 985.9 +/- 20.7 | 998.6 +/- 8.5 | 966.6 +/- 7.3 |
| Rounds with a Byzantine primary | 59.0 +/- 0.0 | 37.9 +/- 6.5 | 59.0 +/- 0.0 | 3.4 +/- 1.4 |
| Mean |E(r)| | 20.00 +/- 0.00 | 17.50 +/- 0.60 | 20.00 +/- 0.00 | 14.20 +/- 0.08 |
| Honest node-rounds excluded | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |
| Forked heights | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 | 0.0 +/- 0.0 |

- Withhold, excluded node-rounds: node 0: 849, node 1: 784, node 2: 862, node 3: 926, node 4: 882, node 5: 677

- Equivocate, excluded node-rounds: node 0: 1938, node 1: 1911, node 2: 1916, node 3: 1912, node 4: 1944, node 5: 1916
- Withhold, paired ON - OFF missed-proposal losses: mean -4.00, 95% CI approx [-6.13, -1.87]

**Reading (e).**
- **Withhold exercises M(v) only.** I = 0 and C = 0, and the effect matches tamper
  exactly: 10.7 -> 6.7 lost rounds. That's because the random draw sits in the same
  place, so the same rounds misbehave.
- **Equivocate exercises C(v) only.** Some voter equivocates in about 121 of 199
  rounds. Liveness is unaffected (0 lost rounds in both modes), because the fake
  digest can gather at most 6 Prepares, which is below f+1 = 7. With w2 = 3, every
  equivocator is excluded almost at once (mean |E(r)| = 14.2, and Byzantine primary
  rounds fall from 59 to 3.4). So eligibility removes equivocators from the proposer
  role even though their votes did no harm here.

## Step 2: TPS check (Table 4.1). Reported only, nothing changed

**Which node's CSV.** No single node's. The per-block CSV has no node-id column.
*Every* node appends one row per block it finalises, so each file holds about
20 rows per block. `plot-results.py` loads it with `pd.read_csv` and takes `mean()`
(or `groupby(...).mean()`) over all rows. Any Table 4.1 TPS value from these files is
therefore the mean over all 20 nodes' rows. I can't see the thesis, so I can't tell
which CSV Table 4.1 used. The rows below cover every per-block CSV in the repo.

**Was `m_cryptoSignDelay` 0?** Yes, for some rows in every file. Each row's TPS is
`tx / max(finality + d, 0.001)`, so `d = tx/tps - finality` recovers the sign delay
that row actually used (`scratch/qchain/check_sign_delay.py`). The variable is only
set when a node is primary, so node k writes d = 0 for every block committed before
its first turn as primary, at round k (round 20 for node 0). For the corrected seed-1
runs this predicts exactly 190 rows, and 190 are observed.

| file | rows | rows d=0 | % | mean TPS as logged | mean TPS with d set correctly | change |
|---|---|---|---|---|---|---|
| byz_clean.csv | 3960 | 171 | 4.3 | 762.04 | 753.13 | -1.2% |
| byz_test.csv | 3820 | 171 | 4.5 | 762.07 | 752.73 | -1.2% |
| csv/ecdsa_baseline.csv | 23706 | 11115 | 46.9 | 11376.05 | 4921.53 | -56.7% |
| csv/falcon_actual.csv | 21968 | 9357 | 42.6 | 6307.58 | 1937.26 | -69.3% |
| csv/latency_vs_load.csv | 11460 | 11424 | 99.7 | 43114.88 | 9188.96 | -78.7% |
| csv/pote_node_scaling.csv | 8475 | 8475 | 100.0 | 3301.50 | 799.81 | -75.8% |
| csv/pq_dpol_baseline.csv | 33660 | 33224 | 98.7 | 1257.71 | 1163.59 | -7.5% |
| csv/telecom_high_throughput.csv | 11400 | 11400 | 100.0 | 50979.34 | 3743.74 | -92.7% |
| csv_2/pbft_benchmark_data.csv | 18363 | 2687 | 14.6 | 1542.37 | 1650.91 | +7.0% |
| pote_node_scaling.csv | 3091 | 1292 | 41.8 | 1008.78 | 894.85 | -11.3% |
| pote_tx15.csv | 2268 | 1117 | 49.3 | 637.71 | 576.59 | -9.6% |
| pote_tx50.csv | 823 | 175 | 21.3 | 2031.38 | 1771.89 | -12.8% |
| pq_dpol_baseline.csv | 31960 | 2888 | 9.0 | 601.98 | 587.56 | -2.4% |
| topo_mesh.csv | 1960 | 171 | 8.7 | 771.56 | 753.56 | -2.3% |
| topo_ring.csv | 1980 | 190 | 9.6 | 459.43 | 454.26 | -1.1% |
| topo_star.csv | 1980 | 190 | 9.6 | 862.86 | 837.30 | -3.0% |

- **Current 12-column files** (`byz_*`, `topo_*`, `pq_dpol_baseline.csv`,
  `pote_*.csv`): 4 % to 49 % of rows used d = 0. Using the correct delay would lower
  the mean TPS by 1 % to 13 %.
- **Older 9-column files** in `csv/` and `csv_2/`: 43 % to 100 % of rows look like
  d = 0. These files predate the current code and **may have used a different TPS
  formula with no sign-delay term**, so "d = 0" there may be the formula rather than
  this bug. The "corrected" column is not reliable for them. The Falcon/ECDSA files
  (`csv/falcon_actual.csv`, `csv/ecdsa_baseline.csv`) matter most: this is the
  comparison the sign delay is meant to show, and roughly half of their rows don't
  include it.
- **Tell me which file Table 4.1 comes from**, and I'll give the exact effect and a
  fix: either the primary's delay `tx * per-tx sign time` in `FinalizeBlock`, or
  filtering the table to the primary's rows.
