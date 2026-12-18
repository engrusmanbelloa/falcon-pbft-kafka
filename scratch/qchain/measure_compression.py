#!/usr/bin/env python3
"""
Measure real Zstd (level 3) and Snappy compression on serialised Q-Chain
blocks of 10k..100k transactions, in three signature encodings, next to the
Eq 3.64 projection saving(S) = 52.74 * (1 - exp(-S / 16807)).

Block layout reproduces Block::Serialize / Transaction::Serialize in
qchain-node.cc exactly:
    height|timestamp|creatorId|previousHash|hash|signature|txCount
    \n txId|offset|senderId|timestamp|payload|signature      (one line per tx)
Numbers are printed the way std::stringstream prints them (doubles with 6
significant digits), payloads use the four telecom types of
GenerateTransaction(), txId is the generation time in ns.

Encodings:
  hex     - as the simulator writes now: 666 pseudo-random bytes from the
            SHA-256 counter-mode expansion, hex-encoded (1,332 chars)
  falcon  - 666 random binary bytes per signature, length-prefixed
            ("#666:" + bytes): models real Falcon-512 (near-incompressible)
  ecdsa   - 64 random binary bytes per signature, length-prefixed
The block signature uses the same encoding as the transaction signatures.

Usage: python3 measure_compression.py <out.csv> [seed]
"""
import csv
import hashlib
import math
import os
import random
import sys

import snappy
import zstandard

ZSTD_LEVEL = 3
SIZES = list(range(10000, 100001, 10000))
TYPES = ["5G_SLICE_ALLOC_", "SLA_AUDIT_", "BSS_BILLING_UPDATE_", "AUTH_HANDOVER_"]


def g6(x):
    """std::stringstream default formatting of a double (%g, 6 digits)."""
    return "%g" % x


def hex_surrogate(seed: bytes, n=666):
    """ExpandSignature(): iterated SHA-256 of seed|counter, hex-encoded."""
    raw = bytearray()
    c = 0
    while len(raw) < n:
        raw += hashlib.sha256(seed + b"|" + str(c).encode()).digest()
        c += 1
    return raw[:n].hex().encode()


def signature(enc, rng, msg: bytes):
    if enc == "hex":
        digest = hashlib.sha256(msg).hexdigest().encode()
        return hex_surrogate(b"FALCON512|" + digest)
    n = 666 if enc == "falcon" else 64
    return b"#%d:" % n + rng.randbytes(n)


def build_block(n_tx, enc, rng, t0=150.0):
    # ~100 tx/s network-wide (20 nodes x ~5 tx/s), as GenerateTransaction()
    lines = []
    t = t0 - n_tx / 100.0
    for i in range(n_tx):
        t += rng.uniform(0.0, 0.02)
        tx_id = int(t * 1e9)
        payload = (TYPES[rng.randint(0, 3)] + str(tx_id % 10000)).encode()
        sig = signature(enc, rng, payload)
        lines.append(b"%d|%d|%d|%s|%s|%s" % (tx_id, 1000 + i, rng.randint(0, 19),
                                            g6(t).encode(), payload, sig))
    prev = hashlib.sha256(b"prev").hexdigest().encode()
    h = hashlib.sha256(b"block%d" % n_tx).hexdigest().encode()
    head = b"%d|%s|%d|%s|%s|%s|%d" % (51, g6(t0).encode(), 7, prev, h,
                                      signature(enc, rng, h), n_tx)
    return head + b"".join(b"\n" + l for l in lines)


def projection(S):
    return 52.74 * (1 - math.exp(-S / 16807))


def main():
    out = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    zc = zstandard.ZstdCompressor(level=ZSTD_LEVEL)
    rows = []
    for enc in ("hex", "falcon", "ecdsa"):
        for n in [15] + SIZES:
            rng = random.Random(seed * 1000003 + n)
            raw = build_block(n, enc, rng)
            z = len(zc.compress(raw))
            s = len(snappy.compress(raw))
            rows.append(dict(encoding=enc, tx=n, raw_bytes=len(raw),
                             bytes_per_tx=round(len(raw) / n, 1),
                             zstd_bytes=z, zstd_cr=round(z / len(raw), 4),
                             zstd_saving_pct=round(100 * (1 - z / len(raw)), 2),
                             snappy_bytes=s, snappy_cr=round(s / len(raw), 4),
                             snappy_saving_pct=round(100 * (1 - s / len(raw)), 2),
                             eq358_saving_pct=round(projection(n), 2),
                             eq358_cr=round(1 - projection(n) / 100, 4)))
            print(rows[-1], flush=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
