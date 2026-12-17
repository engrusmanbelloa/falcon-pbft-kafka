# Round 4 outputs

| File | Contents |
|---|---|
| `THESIS_NUMBERS.md` | Current thesis value against the new mean +/- sd, receipt- (R) and proposal-anchored (P), flagged > 2 %; headline table; monotonicity answer; text claims that change |
| `COMPRESSION.md` | Zstd-3 and Snappy on full-signature blocks: at 10k-100k bytes, at 10k-100k transactions (PQ-DPoL's actual Fig 2 axis), and at the 3-19 tx sweep sizes (with the simulator's own measurement) |
| `compression_measured.csv` | Raw compression measurements |
| `tables_receipt.md`, `tables_proposal.md`, `tables_merged.md` | Analysis output for each anchor, and merged |
| `figures/receipt_anchored/`, `figures/proposal_anchored/` | All Chapter 4 figures; Fig 4.7 is against data size in bytes |
| `pooled_receipt/`, `pooled_proposal/` | 12-column pooled CSVs behind the figures |
| `runs/<experiment>/<config>_s<seed>/` | 540 runs (blocks.csv with 15 columns, rounds.csv, attack_ts.csv, stdout.txt) |
| `_check/` | The 15-tx byte-identity check and the first `--propCols` test |

**Reproduce** (ns-3 root):
```
./ns3 build qchain-simulator
scratch/qchain/run_round4.sh thesis-results/round4/runs 10
for a in receipt proposal; do ANCHOR=$a python3 scratch/qchain/analyze_round4.py thesis-results/round4/runs thesis-results/round4/pooled_$a thesis-results/round4/tables_$a.md; done
python3 scratch/qchain/merge_round4.py thesis-results/round4/tables_{receipt,proposal,merged}.md
python3 scratch/qchain/measure_compression_r4.py thesis-results/round4/compression_measured.csv 10   # needs zstandard, python-snappy
python3 scratch/qchain/report_compression_r4.py
MPLBACKEND=Agg python3 scratch/qchain/plot_round4.py
```
