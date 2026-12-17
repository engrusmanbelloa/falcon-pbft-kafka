#!/usr/bin/env python3
"""
Round 4 compression measurement on full-signature blocks (binary Falcon-512
666 B, binary ECDSA 64 B; every transaction signed, as --fullSigs=true writes
them). Zstd level 3 and Snappy, 10 seeds each.

Three size axes:
  bytes   blocks of ~10,000 ... 100,000 BYTES (whole transactions, the block
          closest to the target size; actual size reported)
  txs     blocks of 10,000 ... 100,000 TRANSACTIONS (PQ-DPoL Fig 2's axis is
          "Data Size (Transactions)")
  sweep   blocks of 3 ... 19 transactions (the 3-19 tx sweep)

Block layout: measure_compression.build_block (reproduces Block::Serialize /
Transaction::Serialize; "#<len>:" + raw bytes for binary signatures, exactly
WriteSig in qchain-node.cc).

usage: measure_compression_r4.py <out.csv> [nseeds]
"""
import csv
import os
import random
import statistics as st
import sys

import snappy
import zstandard

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from measure_compression import build_block, projection  # noqa: E402

TARGETS = list(range(10000, 100001, 10000))
zc = zstandard.ZstdCompressor(level=3)


def measure(raw):
    z, s = len(zc.compress(raw)), len(snappy.compress(raw))
    return len(raw), z, s


def block_of_bytes(enc, target, rng_seed):
    """Whole-transaction block whose size is closest to `target` bytes;
    returns (block, transaction count)."""
    per_tx = 722 if enc == "falcon" else 119
    n = max(1, round(target / per_tx))
    best, best_k = None, 0
    for k in range(max(1, n - 3), n + 4):
        raw = build_block(k, enc, random.Random(rng_seed * 7919 + k))
        if best is None or abs(len(raw) - target) < abs(len(best) - target):
            best, best_k = raw, k
    return best, best_k


def main():
    out = sys.argv[1]
    nseeds = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    rows = []
    for enc in ("falcon", "ecdsa"):
        cases = ([("bytes", t) for t in TARGETS] + [("txs", t) for t in TARGETS]
                 + [("sweep", t) for t in range(3, 20)])
        for axis, x in cases:
            for seed in range(1, nseeds + 1):
                if axis == "bytes":
                    # (tx count from the builder: binary signatures may
                    # contain newline bytes, so lines cannot be counted)
                    raw, ntx = block_of_bytes(enc, x, seed)
                else:
                    if axis == "txs" and seed > 3:
                        continue  # 10k-100k-tx blocks vary < 0.05 pp; 3 seeds suffice
                    raw = build_block(x, enc, random.Random(seed * 1000003 + x))
                    ntx = x
                u, z, s = measure(raw)
                rows.append(dict(encoding=enc, axis=axis, x=x, seed=seed, tx=ntx,
                                 raw_bytes=u, zstd_bytes=z, snappy_bytes=s,
                                 zstd_cr=z / u, snappy_cr=s / u,
                                 zstd_saving=100 * (1 - z / u),
                                 snappy_saving=100 * (1 - s / u)))
            print(enc, axis, x, flush=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
