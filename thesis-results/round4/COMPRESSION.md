# Compression by data size in bytes (round 4)

Measured on serialised **full-signature blocks**, exactly as `--fullSigs=true` writes them:
- Every transaction carries a binary signature, Kafka padding included: Falcon-512 666 B, ECDSA 64 B.
- Signatures are written as `#<len>:` + raw bytes, the same layout as `Block::Serialize`.
- Zstd is level 3 (python-zstandard); Snappy is python-snappy.
- Each value is the mean +/- sd over 10 seeds (3 seeds for the 10k-100k-transaction blocks, whose sd is below 0.04 pp).
- CR = S_c / S_u (Eq 3.42). Saving = 100 (1 - CR) (Eq 3.61).
- Script: `scratch/qchain/measure_compression_r4.py`. Raw data: `compression_measured.csv`.

## What PQ-DPoL's Figure 2 actually plots

I read the published figure (Kim et al., 2024, *Applied Sciences* 14(18):8394, Fig 2, image `applsci-14-08394-g002`):
- **x-axis:** "Data Size (Transactions)", ticks 20,000-100,000. The points are at 10,000, 20,000, ... 100,000 *transactions*.
- **y-axis:** "Compression Ratio (%)", rising from about 20.5 % to a peak of 42.12 % at 80,000. A *rising* "ratio" is what Eq 3.61 calls a saving.
- **Text:** "The compression algorithm was tested with varying data sizes ranging from 10,000 to 100,000 transactions."
- **Bytes:** the paper never states the data size in bytes, or what a transaction contains.

**The axis is transactions, not bytes.** So:
- **Part 1** measures at the *numbers* on that axis read as bytes (10,000-100,000 B), as requested.
- **Part 2** measures at 10,000-100,000 *transactions*, which is what PQ-DPoL actually plotted.
- **Part 3** measures at the real block sizes of the 3-19 tx sweep.

## Part 1: data size in bytes (10,000-100,000 B)

Each block holds whole transactions; its size is the closest achievable to the target. The tx column gives how many transactions that is.

| Target (B) | Falcon: tx, actual B | Falcon Zstd CR | Falcon Zstd saving % | Falcon Snappy CR | Falcon Snappy saving % | ECDSA: tx, actual B | ECDSA Zstd CR | ECDSA Zstd saving % | ECDSA Snappy CR | ECDSA Snappy saving % | PQ-DPoL Fig 2 value at this x (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10,000 | 13, 10,173 | 0.9739 +/- 0.0025 | 2.61 +/- 0.25 | 1.0005 +/- 0.0001 | -0.05 +/- 0.01 | 84, 10,020 | 0.7399 +/- 0.0023 | 26.01 +/- 0.23 | 0.8338 +/- 0.0263 | 16.62 +/- 2.63 | 20.5 (x = transactions) |
| 20,000 | 27, 20,232 | 0.9762 +/- 0.0132 | 2.38 +/- 1.32 | 1.0002 +/- 0.0002 | -0.02 +/- 0.02 | 170, 19,994 | 0.7428 +/- 0.0021 | 25.72 +/- 0.21 | 0.8323 +/- 0.0161 | 16.77 +/- 1.61 | 28.0 (x = transactions) |
| 30,000 | 41, 30,324 | 0.9652 +/- 0.0016 | 3.48 +/- 0.16 | 1.0002 +/- 0.0000 | -0.02 +/- 0.00 | 255, 29,991 | 0.7399 +/- 0.0017 | 26.01 +/- 0.17 | 0.8236 +/- 0.0073 | 17.64 +/- 0.73 | 34.1 (x = transactions) |
| 40,000 | 54, 39,678 | 0.9647 +/- 0.0032 | 3.53 +/- 0.32 | 1.0002 +/- 0.0000 | -0.02 +/- 0.00 | 339, 39,784 | 0.7389 +/- 0.0016 | 26.11 +/- 0.16 | 0.8248 +/- 0.0081 | 17.52 +/- 0.81 | 38.5 (x = transactions) |
| 50,000 | 68, 49,762 | 0.9626 +/- 0.0019 | 3.74 +/- 0.19 | 0.9996 +/- 0.0017 | 0.04 +/- 0.17 | 423, 49,611 | 0.7383 +/- 0.0014 | 26.17 +/- 0.14 | 0.8225 +/- 0.0080 | 17.75 +/- 0.80 | 40.8 (x = transactions) |
| 60,000 | 82, 59,829 | 0.9622 +/- 0.0007 | 3.78 +/- 0.07 | 0.9996 +/- 0.0014 | 0.04 +/- 0.14 | 507, 59,420 | 0.7368 +/- 0.0013 | 26.32 +/- 0.13 | 0.8180 +/- 0.0023 | 18.20 +/- 0.23 | 41.2 (x = transactions) |
| 70,000 | 96, 69,916 | 0.9619 +/- 0.0010 | 3.81 +/- 0.10 | 1.0000 +/- 0.0002 | -0.00 +/- 0.02 | 591, 69,238 | 0.7372 +/- 0.0007 | 26.28 +/- 0.07 | 0.8229 +/- 0.0060 | 17.71 +/- 0.60 | 40.9 (x = transactions) |
| 80,000 | 110, 79,980 | 0.9622 +/- 0.0005 | 3.78 +/- 0.05 | 1.0000 +/- 0.0001 | 0.00 +/- 0.01 | 675, 79,033 | 0.7377 +/- 0.0010 | 26.23 +/- 0.10 | 0.8297 +/- 0.0323 | 17.03 +/- 3.23 | 42.12 (x = transactions) |
| 90,000 | 124, 90,065 | 0.9623 +/- 0.0007 | 3.77 +/- 0.07 | 1.0000 +/- 0.0003 | 0.00 +/- 0.03 | 759, 88,853 | 0.7377 +/- 0.0010 | 26.23 +/- 0.10 | 0.8178 +/- 0.0009 | 18.22 +/- 0.09 | 41.5 (x = transactions) |
| 100,000 | 138, 100,147 | 0.9625 +/- 0.0007 | 3.75 +/- 0.07 | 0.9998 +/- 0.0006 | 0.02 +/- 0.06 | 843, 98,615 | 0.7383 +/- 0.0007 | 26.17 +/- 0.07 | 0.8197 +/- 0.0042 | 18.03 +/- 0.42 | 42.0 (x = transactions) |

## Part 2: data size in transactions (PQ-DPoL's actual axis)

| Transactions | Falcon block (MB) | Falcon Zstd CR | Falcon Zstd saving % | Falcon Snappy saving % | ECDSA block (MB) | ECDSA Zstd CR | ECDSA Zstd saving % | ECDSA Snappy saving % | PQ-DPoL Fig 2 (%) | Eq 3.64 projection (%) |
|---|---|---|---|---|---|---|---|---|---|---|
| 10,000 | 7.2 | 0.9695 +/- 0.0001 | 3.05 +/- 0.01 | 0.05 +/- 0.02 | 1.16 | 0.7535 +/- 0.0003 | 24.65 +/- 0.03 | 17.17 +/- 0.07 | 20.5 | 23.65 |
| 20,000 | 14.4 | 0.9693 +/- 0.0000 | 3.07 +/- 0.00 | 0.05 +/- 0.02 | 2.34 | 0.7518 +/- 0.0002 | 24.82 +/- 0.02 | 17.27 +/- 0.03 | 28.0 | 36.70 |
| 30,000 | 21.6 | 0.9680 +/- 0.0000 | 3.20 +/- 0.00 | 0.06 +/- 0.01 | 3.53 | 0.7478 +/- 0.0001 | 25.22 +/- 0.01 | 17.75 +/- 0.01 | 34.1 | 43.89 |
| 40,000 | 28.9 | 0.9669 +/- 0.0000 | 3.31 +/- 0.00 | 0.07 +/- 0.01 | 4.73 | 0.7443 +/- 0.0001 | 25.57 +/- 0.01 | 18.10 +/- 0.01 | 38.5 | 47.86 |
| 50,000 | 36.1 | 0.9663 +/- 0.0000 | 3.37 +/- 0.00 | 0.06 +/- 0.01 | 5.93 | 0.7422 +/- 0.0003 | 25.78 +/- 0.03 | 18.31 +/- 0.01 | 40.8 | 50.05 |
| 60,000 | 43.3 | 0.9658 +/- 0.0000 | 3.42 +/- 0.00 | 0.05 +/- 0.01 | 7.13 | 0.7408 +/- 0.0001 | 25.92 +/- 0.01 | 18.43 +/- 0.01 | 41.2 | 51.25 |
| 70,000 | 50.5 | 0.9655 +/- 0.0000 | 3.45 +/- 0.00 | 0.05 +/- 0.00 | 8.32 | 0.7399 +/- 0.0001 | 26.01 +/- 0.01 | 18.54 +/- 0.01 | 40.9 | 51.92 |
| 80,000 | 57.8 | 0.9653 +/- 0.0000 | 3.47 +/- 0.00 | 0.05 +/- 0.00 | 9.52 | 0.7393 +/- 0.0001 | 26.07 +/- 0.01 | 18.61 +/- 0.00 | 42.12 | 52.29 |
| 90,000 | 65.0 | 0.9651 +/- 0.0000 | 3.49 +/- 0.00 | 0.05 +/- 0.01 | 10.72 | 0.7387 +/- 0.0003 | 26.13 +/- 0.03 | 18.67 +/- 0.02 | 41.5 | 52.49 |
| 100,000 | 72.2 | 0.9649 +/- 0.0000 | 3.51 +/- 0.00 | 0.05 +/- 0.01 | 11.92 | 0.7382 +/- 0.0001 | 26.18 +/- 0.01 | 18.73 +/- 0.01 | 42.0 | 52.60 |

## Part 3: the real block sizes of the 3-19 tx sweep

The simulator compresses every finalised block with libzstd level 3 (`CompressBlock`). The **Simulator** columns are its own measurement in the round-4 sweep runs (Falcon, full signatures; mean over 10 seeds of the per-run mean over all rows). The other columns are this script's measurement on blocks of the same transaction count. ECDSA blocks of these sizes are given for comparison (the sweep itself is Falcon only).

| Tx | Simulator block (B) | Simulator Zstd CR | Simulator Zstd saving % | Script Falcon block (B) | Falcon Zstd saving % | Falcon Snappy saving % | ECDSA block (B) | ECDSA Zstd saving % | ECDSA Snappy saving % |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2975 +/- 0 | 1.0032 +/- 0.0002 | -0.32 +/- 0.02 | 2,970 | -0.34 +/- 0.00 | -0.17 +/- 0.00 | 555 | 3.43 +/- 1.02 | -0.71 +/- 0.62 |
| 4 | 3695 +/- 1 | 1.0017 +/- 0.0003 | -0.17 +/- 0.03 | 3,690 | -0.27 +/- 0.00 | -0.14 +/- 0.00 | 679 | 6.69 +/- 1.61 | 1.01 +/- 1.75 |
| 5 | 4415 +/- 1 | 0.9997 +/- 0.0004 | 0.03 +/- 0.04 | 4,410 | -0.23 +/- 0.00 | -0.11 +/- 0.00 | 792 | 8.10 +/- 0.89 | 0.76 +/- 2.23 |
| 6 | 5135 +/- 1 | 0.9960 +/- 0.0009 | 0.40 +/- 0.09 | 5,130 | 0.18 +/- 0.78 | -0.10 +/- 0.00 | 909 | 10.30 +/- 1.86 | 2.54 +/- 1.91 |
| 7 | 5855 +/- 1 | 0.9915 +/- 0.0009 | 0.85 +/- 0.09 | 5,848 | 0.51 +/- 0.88 | -0.09 +/- 0.01 | 1,023 | 11.86 +/- 0.98 | 3.75 +/- 3.39 |
| 8 | 6575 +/- 1 | 0.9867 +/- 0.0007 | 1.33 +/- 0.07 | 6,574 | 1.02 +/- 1.03 | -0.08 +/- 0.00 | 1,142 | 13.06 +/- 1.01 | 4.36 +/- 3.75 |
| 9 | 7296 +/- 1 | 0.9834 +/- 0.0003 | 1.66 +/- 0.03 | 7,291 | 1.79 +/- 0.71 | -0.07 +/- 0.01 | 1,256 | 14.33 +/- 0.61 | 3.52 +/- 4.13 |
| 10 | 8016 +/- 1 | 0.9812 +/- 0.0007 | 1.88 +/- 0.07 | 8,008 | 2.16 +/- 0.29 | -0.06 +/- 0.00 | 1,374 | 15.19 +/- 0.70 | 6.29 +/- 4.21 |
| 11 | 8736 +/- 1 | 0.9793 +/- 0.0005 | 2.07 +/- 0.05 | 8,731 | 2.50 +/- 0.32 | -0.06 +/- 0.00 | 1,491 | 15.27 +/- 0.63 | 7.57 +/- 3.32 |
| 12 | 9456 +/- 1 | 0.9778 +/- 0.0004 | 2.22 +/- 0.04 | 9,450 | 2.51 +/- 0.12 | -0.05 +/- 0.00 | 1,618 | 16.98 +/- 0.85 | 9.26 +/- 3.03 |
| 13 | 10176 +/- 1 | 0.9763 +/- 0.0003 | 2.37 +/- 0.03 | 10,168 | 2.49 +/- 0.31 | -0.05 +/- 0.00 | 1,719 | 16.80 +/- 0.59 | 7.60 +/- 4.03 |
| 14 | 10896 +/- 1 | 0.9751 +/- 0.0004 | 2.49 +/- 0.04 | 10,883 | 2.69 +/- 0.16 | -0.04 +/- 0.01 | 1,848 | 17.72 +/- 0.57 | 7.93 +/- 4.38 |
| 15 | 11616 +/- 1 | 0.9743 +/- 0.0004 | 2.57 +/- 0.04 | 11,610 | 2.74 +/- 0.13 | -0.04 +/- 0.00 | 1,962 | 18.43 +/- 0.59 | 9.74 +/- 3.16 |
| 16 | 12336 +/- 1 | 0.9735 +/- 0.0004 | 2.65 +/- 0.04 | 12,334 | 2.88 +/- 0.14 | -0.04 +/- 0.01 | 2,076 | 18.77 +/- 0.78 | 9.93 +/- 3.45 |
| 17 | 13056 +/- 1 | 0.9727 +/- 0.0003 | 2.73 +/- 0.03 | 13,044 | 2.92 +/- 0.19 | -0.04 +/- 0.00 | 2,204 | 19.76 +/- 0.69 | 10.55 +/- 4.65 |
| 18 | 13776 +/- 1 | 0.9722 +/- 0.0003 | 2.78 +/- 0.03 | 13,771 | 3.12 +/- 0.16 | -0.04 +/- 0.00 | 2,310 | 19.79 +/- 0.67 | 9.81 +/- 5.40 |
| 19 | 14496 +/- 1 | 0.9716 +/- 0.0002 | 2.84 +/- 0.02 | 14,494 | 2.95 +/- 0.19 | -0.03 +/- 0.00 | 2,435 | 20.12 +/- 0.69 | 11.17 +/- 4.18 |

## Findings

1. **Falcon blocks barely compress, at any size.**
   - From 10 kB to 100 kB, Zstd saves 2.4-3.8 % and Snappy -0.05-0.04 % (Snappy's CR is about 1.000).
   - At 10k-100k transactions (7-72 MB), Zstd saves 3.05-3.51 %.
   - The only compressible part is the short text fields (ids, offsets, timestamps, payload). 666 of the roughly 720 bytes in each transaction are signature, and the signature is incompressible.
2. **ECDSA blocks compress moderately.**
   - At 10-100 kB, Zstd saves 25.7-26.3 % and Snappy 16.6-18.2 %.
   - The text fields are about half of a 119-byte ECDSA transaction.
3. **There is no saturation curve in data size.**
   - Above about 10 kB the saving is flat within 1.5 pp, in bytes and in transactions alike.
   - It rises only for the very small blocks of the 3-19 tx sweep: below about 2 kB for ECDSA (3-20 %), and Falcon blocks of 3-5 tx are slightly *expanded* (CR > 1).
4. **The comparison with PQ-DPoL does not hold for blocks like ours.**
   - PQ-DPoL's 20.5-42.1 % (Snappy, on their own transaction data) cannot be reproduced on Falcon-signed blocks, where Snappy saves about 0 %.
   - The thesis's Eq 3.64 curve (23.7 % -> 52.7 %) is a fit to PQ-DPoL's points scaled by an lzbench factor. It does not describe these blocks in any encoding.
5. **What the thesis can say.**
   - Measured Zstd level 3 on full-signature Falcon-512 blocks saves about 2-4 % of storage and replication bandwidth.
   - Compression does not offset Falcon's signature overhead: a compressed Falcon block is still about 6 times the size of an uncompressed ECDSA block holding the same transactions.
