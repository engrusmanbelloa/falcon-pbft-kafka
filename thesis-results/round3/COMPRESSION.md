# Compression recheck (Sections 4.2.6 to 4.2.8)

## 1a. Where the thesis compression numbers come from

All seven numbers come from one formula in `plot-results.py`. None comes from a simulation.

**The model (Eq 3.56), `plot-results.py:188-209`:**
```python
188  _R_MAX_ZSTD   = 52.74   # % asymptotic saving - Zstd on Falcon-512 data
189                           # (lzbench Zstd-1: 65.36% x Falcon scale 0.8069)
190  _R_MAX_SNAPPY = 42.08   # % asymptotic saving - Snappy on Falcon-512 data
192  _S_HALF       = 16807   # half-saturation constant (transactions)
194  _BYTES_PER_TX = 80      # avg serialised tx size in simulation (bytes)
201      return r_max * (1 - np.exp(-S / _S_HALF))          # _saving(S)
209      return 1 - _saving(S, r_max) / 100                 # _CR(S)
```

**The figures:**
- Fig 4.7, `plot_compression_vs_size`, line 294: `zstd_CR = _CR(sizes, _R_MAX_ZSTD)`.
- Fig 4.8, `plot_storage_saving`, lines 340-343: `raw_kb = sizes * _BYTES_PER_TX / 1024`, `compressed_kb = raw_kb * _CR(...)`, `saving_pct = _saving(...)`. The 80k annotation is at line 376.
- Fig 4.9, `plot_bandwidth_reduction`, lines 398-400: `BR_pct = _saving(...)`, `raw_mb = sizes * _BYTES_PER_TX * (n_nodes-1) / 1e6`, `saved_mb = BR_pct / 100 * raw_mb`.

None of these functions reads a CSV. The simulator's own Zstd measurement (`CompressBlock`, `qchain-node.cc`) feeds only the per-block CSV. Neither Figure 4.7-4.9 nor the text of Sections 4.2.6-4.2.8 uses it.

**How each thesis number follows from the formula:**

| Thesis number | Calculation | Value | Exact? |
|---|---|---|---|
| 23.7 % at 10k | 52.74 (1 - e^(-10000/16807)) | 23.65 | yes |
| 52.3 % at 80k | 52.74 (1 - e^(-80000/16807)) | 52.29 | yes |
| 52.7 % at 100k | 52.74 (1 - e^(-100000/16807)) = 52.60; the 52.7 % is the asymptote r_max = 52.74 | 52.60 / 52.74 | asymptote, rounded |
| CR 0.763 to 0.473 | 1 - saving/100 at 10k and 100k | 0.7635, 0.4740 | yes |
| 319 MB | 80,000 tx x 80 B x 0.5229 x 100 blocks / 2^20 | 319.1 MiB | yes; 80 B/tx and 100 blocks are assumed, not measured |
| 79.1 MB | 100,000 x 80 B x 19 peers x 0.5260 / 10^6, which is what Fig 4.9 plots | 79.96 MB | **not exact**; no combination of the code's constants gives 79.1. The nearest are 79.0 (79 B, 19 peers, MB) and 79.3 (79 B, 20 nodes, MiB) |
| 47.5 GB | 79.1 MB x 600 rounds | 47.46 GB | yes, if 600 rounds. But 600 rounds in 300 s means tau = 0.5 s, whereas 4.2.7 assumes 100 blocks in 300 s (tau = 3 s) |

The only inputs are `_R_MAX_ZSTD`, `_S_HALF` and `_BYTES_PER_TX`, so all of these numbers are projections from the model. Two further problems:
- **The 80 B/tx constant is not what the simulator serialises.** A simulated Falcon transaction is about 1,380 B with hex signatures and about 720 B with binary signatures. Even an ECDSA transaction is 119 B (see the table below).
- **The 4.2.8 claim** that Zstd brings Falcon's bandwidth "below the equivalent ECDSA cost above 50,000 transactions" depends only on the curve.

## 1b. Real compression on serialised blocks

**How it was measured:** `scratch/qchain/measure_compression.py`, with raw numbers in `compression_measured.csv`.
- The script rebuilds blocks byte for byte the way `Block::Serialize` / `Transaction::Serialize` write them: the same fields, the same `|` and `\n` delimiters, the same `%g` number format, the same four telecom payload types, and txId = generation time in ns.
- It compresses each whole block in one call with Zstd level 3 (python-zstandard 0.26) and with Snappy (python-snappy).
- **Validation:** a 15-tx hex block from the script is 22,168 B and Zstd saves 48.65 %. The simulator's own 15-tx blocks (round-2 sweep, seed 1) average 22,193 B with a 48.41 % saving. So the script reproduces what the simulator writes.

**The three encodings:**
- **hex:** what the simulator writes now. The 666-byte SHA-256 surrogate is hex-encoded to 1,332 characters.
- **falcon:** 666 random binary bytes per signature, length-prefixed (`#666:` + bytes). This models real Falcon-512, which is near-incompressible.
- **ecdsa:** 64 random binary bytes per signature, length-prefixed.

Every transaction carries a signature, including what would be Kafka padding (see SIGNATURE.md, 2b). The block signature uses the same encoding. Repeating the measurement with other seeds changes the savings by less than 0.1 percentage point.

### Saving % (CR in brackets)

| tx/block | Eq 3.56 projection | hex: Zstd | hex: Snappy | falcon: Zstd | falcon: Snappy | ecdsa: Zstd | ecdsa: Snappy |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 23.65 (0.763) | 48.57 (0.514) | 0.30 (0.997) | 3.06 (0.969) | 0.04 (1.000) | 24.62 (0.754) | 17.21 (0.828) |
| 20,000 | 36.70 (0.633) | 48.57 (0.514) | 0.38 (0.996) | 3.08 (0.969) | 0.03 (1.000) | 24.82 (0.752) | 17.26 (0.827) |
| 30,000 | 43.89 (0.561) | 48.55 (0.515) | 0.35 (0.997) | 3.19 (0.968) | 0.07 (0.999) | 25.24 (0.748) | 17.75 (0.823) |
| 40,000 | 47.86 (0.521) | 48.61 (0.514) | 0.40 (0.996) | 3.31 (0.967) | 0.07 (0.999) | 25.56 (0.744) | 18.10 (0.819) |
| 50,000 | 50.05 (0.500) | 48.61 (0.514) | 0.40 (0.996) | 3.37 (0.966) | 0.05 (1.000) | 25.78 (0.742) | 18.31 (0.817) |
| 60,000 | 51.25 (0.488) | 48.56 (0.514) | 0.34 (0.997) | 3.42 (0.966) | 0.06 (0.999) | 25.92 (0.741) | 18.43 (0.816) |
| 70,000 | 51.92 (0.481) | 48.59 (0.514) | 0.39 (0.996) | 3.45 (0.966) | 0.05 (1.000) | 26.02 (0.740) | 18.55 (0.815) |
| 80,000 | 52.29 (0.477) | 48.59 (0.514) | 0.41 (0.996) | 3.47 (0.965) | 0.06 (0.999) | 26.06 (0.739) | 18.61 (0.814) |
| 90,000 | 52.49 (0.475) | 48.59 (0.514) | 0.44 (0.996) | 3.49 (0.965) | 0.05 (1.000) | 26.13 (0.739) | 18.66 (0.813) |
| 100,000 | 52.60 (0.474) | 48.60 (0.514) | 0.42 (0.996) | 3.51 (0.965) | 0.05 (1.000) | 26.17 (0.738) | 18.72 (0.813) |
| *15 (for reference)* | 0.05 (1.000) | 48.65 (0.514) | -0.03 (1.000) | 2.59 (0.974) | -0.04 (1.000) | 19.49 (0.805) | 7.26 (0.927) |

### Block sizes and bytes per transaction

| tx/block | hex raw / Zstd | falcon raw / Zstd | ecdsa raw / Zstd |
|---:|---|---|---|
| 10,000 | 13.81 MB / 7.10 MB (1,380 B/tx) | 7.19 MB / 6.97 MB (719 B/tx) | 1.16 MB / 0.88 MB (116 B/tx) |
| 80,000 | 110.6 MB / 56.9 MB (1,383 B/tx) | 57.8 MB / 55.8 MB (722 B/tx) | 9.52 MB / 7.04 MB (119 B/tx) |
| 100,000 | 138.3 MB / 71.1 MB (1,383 B/tx) | 72.2 MB / 69.7 MB (722 B/tx) | 11.9 MB / 8.80 MB (119 B/tx) |

## What this means for the thesis

1. **There is no saturation curve.** Zstd's saving is flat in block size from 10k to 100k transactions in every encoding: within 0.1 pp for hex and within 0.5 pp for binary Falcon, and it is already reached at 15 tx. Zstd level 3 has a window of a few MB, but signature bytes are random, so a larger block gives it nothing more to exploit. The rising curve of Eq 3.56 is a property of the fitted model (and of the PQ-DPoL data it was fitted to), not of these blocks.
2. **Real Falcon blocks compress by about 3 %, not 52.7 %.** The 48.6 % measured on hex blocks is almost exactly the hex redundancy: 666 B written as 1,332 characters, so the best possible saving on the signature is 50 %. The binary encoding without compression (722 B/tx) is already smaller than hex compressed with Zstd (711 B/tx). The remaining 3 % comes from the text fields (txId, offsets, timestamps, payload).
3. **ECDSA blocks compress more (about 26 %)** because the text fields are a larger share of a 119-byte transaction.
4. **Snappy saves under 0.5 % on hex and Falcon blocks** (it has no entropy coder, so hex text is not compressed) and about 18 % on ECDSA. The PQ-DPoL comparison (42.1 % Snappy) is therefore not reproducible on these blocks either. Their figure was measured on their own data, not these blocks.
5. **Falcon never drops below ECDSA in size.** At 100k transactions a Zstd-compressed Falcon block (69.7 MB) is 7.9 times an *uncompressed* ECDSA block (11.9 MB). The 4.2.7 crossover at about 30,000 transactions and the 4.2.8 claim about 50,000 transactions do not hold for measured data.
6. **Storage and bandwidth recomputed from measurements** (same assumptions as the thesis: 100 blocks per node at 80k tx; 19 peers per block at 100k tx; 600 rounds):

   | Quantity | Thesis (model, 80 B/tx) | Measured, binary Falcon (722 B/tx) | Measured, hex (as simulated) |
   |---|---|---|---|
   | Per-node storage saved, 100 blocks of 80k tx | 319 MB | 191 MiB (3.47 % of 5.38 GiB) | 5,127 MiB (48.6 % of 10.3 GiB) |
   | Bandwidth saved per block, 100k tx, 19 peers | 79.1 MB | 48.2 MB (3.51 % of 1.37 GB) | 1,277 MB (48.6 % of 2.63 GB) |
   | Over 600 rounds | 47.5 GB | 28.9 GB | 766 GB |

   Binary Falcon saves less in absolute terms than the model (191 MiB against 319 MB), even though its blocks are 9 times larger than the 80 B/tx model assumes. The hex column saves far more only because its blocks are 17 times larger and half of each signature is hex redundancy. As a percentage, the Falcon saving is 3.5 %, not 52 %.

**Suggested wording.** Sections 4.2.6-4.2.8 should either:
- (a) present Eq 3.56 explicitly as a projection calibrated on published benchmarks, and state that measured Zstd on binary Falcon-512 blocks saves about 3 %; or
- (b) replace the curves with the measured table above.

The design target CR < 0.7 is met only by the hex surrogate, and only because of its encoding.
