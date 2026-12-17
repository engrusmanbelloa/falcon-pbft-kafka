# Round 3 outputs

| File | Contents |
|---|---|
| `COMPRESSION.md` | Task 1: where 52.7 %, 23.7 %, 52.3 %, CR 0.763/0.473, 319 MB, 79.1 MB and 47.5 GB come from (code lines), and measured Zstd-3 / Snappy on 10k-100k-tx blocks in three encodings against the Eq 3.56 projection |
| `compression_measured.csv` | Raw measurements (`scratch/qchain/measure_compression.py`) |
| `SIGNATURE.md` | Task 2: fragmentation, full signatures, the 15-tx byte-for-byte check, and Table 4.5 re-run (seeds 1-10, thesis / round 2 / round 3) |
| `sig_tables.md` | The tables only (`scratch/qchain/analyze_round3.py`) |
| `PQDPOL.md` | Task 3b: PQ-DPoL TPS, node count, link rate and delay, with file:line |
| `figures/` | `fig_4_4_energy` (uWh), `fig_4_6_signature_overhead` (new data), `fig_4_6b_finality` (new), `fig_4_7_compression_measured` (new) |
| `runs/sigcmp/` | 200 runs: `{falcon,ecdsa}_tx<N>_s<seed>/{blocks.csv,rounds.csv,stdout.txt}` |
| `pooled/` | Pooled CSVs behind Figure 4.6 |
| `check15/` | The 15-tx check runs (default flags, and `--fullSigs=true`) |
| `_test/` | Seed-1 tests of 500-tx Falcon at pacing rates of 100, 80, 50 and 25 Mbit/s |

**Reproduce** (from the ns-3 root):
```
./ns3 build qchain-simulator
scratch/qchain/run_round3.sh thesis-results/round3/runs 10
python3 scratch/qchain/analyze_round3.py
python3 scratch/qchain/measure_compression.py thesis-results/round3/compression_measured.csv 1   # needs zstandard, python-snappy
MPLBACKEND=Agg python3 scratch/qchain/plot_round3.py
```
