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

### C. TPS (Eq. 3.56) is a per-block rate, not the system's throughput
- **What Eq. 3.56 computes.** `tx / (finality + signing delay)` for each block, on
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
