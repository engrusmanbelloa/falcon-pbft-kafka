#!/usr/bin/env python3
"""Write thesis-results/round4/COMPRESSION.md from
compression_measured.csv (measure_compression_r4.py) and the simulator's own
Zstd measurements in the round-4 sweep runs (--fullSigs=true)."""
import csv, glob, math, os, statistics as st

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R4 = os.path.join(ROOT, "thesis-results", "round4")
rows = list(csv.DictReader(open(os.path.join(R4, "compression_measured.csv"))))
for r in rows:
    for k in r:
        if k not in ("encoding", "axis"):
            r[k] = float(r[k])

PQ = dict(zip(range(10000, 100001, 10000), [20.5, 28.0, 34.1, 38.5, 40.8, 41.2, 40.9, 42.12, 41.5, 42.0]))


def g(enc, axis, x, k):
    v = [r[k] for r in rows if r["encoding"] == enc and r["axis"] == axis and r["x"] == x]
    return v


def ms(v, f=".2f"):
    return f"{st.mean(v):{f}} +/- {(st.stdev(v) if len(v) > 1 else 0):{f}}"


def proj(S):
    return 52.74 * (1 - math.exp(-S / 16807))


o = []
P = o.append
P("# Compression by data size in bytes (round 4)\n")
P("Measured on serialised **full-signature blocks**, exactly as `--fullSigs=true` writes them:")
P("- Every transaction carries a binary signature, Kafka padding included: Falcon-512 666 B, ECDSA 64 B.")
P("- Signatures are written as `#<len>:` + raw bytes, the same layout as `Block::Serialize`.")
P("- Zstd is level 3 (python-zstandard); Snappy is python-snappy.")
P("- Each value is the mean +/- sd over 10 seeds (3 seeds for the 10k-100k-transaction blocks, whose sd is below 0.04 pp).")
P("- CR = S_c / S_u (Eq 3.34). Saving = 100 (1 - CR) (Eq 3.53).")
P("- Script: `scratch/qchain/measure_compression_r4.py`. Raw data: `compression_measured.csv`.\n")
P("## What PQ-DPoL's Figure 2 actually plots\n")
P("I read the published figure (Kim et al., 2024, *Applied Sciences* 14(18):8394, Fig 2, image `applsci-14-08394-g002`):")
P("- **x-axis:** \"Data Size (Transactions)\", ticks 20,000-100,000. The points are at 10,000, 20,000, ... 100,000 *transactions*.")
P("- **y-axis:** \"Compression Ratio (%)\", rising from about 20.5 % to a peak of 42.12 % at 80,000. A *rising* \"ratio\" is what Eq 3.53 calls a saving.")
P("- **Text:** \"The compression algorithm was tested with varying data sizes ranging from 10,000 to 100,000 transactions.\"")
P("- **Bytes:** the paper never states the data size in bytes, or what a transaction contains.\n")
P("**The axis is transactions, not bytes.** So:")
P("- **Part 1** measures at the *numbers* on that axis read as bytes (10,000-100,000 B), as requested.")
P("- **Part 2** measures at 10,000-100,000 *transactions*, which is what PQ-DPoL actually plotted.")
P("- **Part 3** measures at the real block sizes of the 3-19 tx sweep.\n")

P("## Part 1: data size in bytes (10,000-100,000 B)\n")
P("Each block holds whole transactions; its size is the closest achievable to the target. The tx column gives how many transactions that is.\n")
P("| Target (B) | Falcon: tx, actual B | Falcon Zstd CR | Falcon Zstd saving % | Falcon Snappy CR | Falcon Snappy saving % | ECDSA: tx, actual B | ECDSA Zstd CR | ECDSA Zstd saving % | ECDSA Snappy CR | ECDSA Snappy saving % | PQ-DPoL Fig 2 value at this x (%) |")
P("|---|---|---|---|---|---|---|---|---|---|---|---|")
for x in range(10000, 100001, 10000):
    c = []
    for enc in ("falcon", "ecdsa"):
        c.append(f"{st.mean(g(enc,'bytes',x,'tx')):.0f}, {st.mean(g(enc,'bytes',x,'raw_bytes')):,.0f}")
        c += [ms(g(enc, 'bytes', x, 'zstd_cr'), '.4f'), ms(g(enc, 'bytes', x, 'zstd_saving')),
              ms(g(enc, 'bytes', x, 'snappy_cr'), '.4f'), ms(g(enc, 'bytes', x, 'snappy_saving'))]
    P(f"| {x:,} | " + " | ".join(c) + f" | {PQ[x]} (x = transactions) |")

P("\n## Part 2: data size in transactions (PQ-DPoL's actual axis)\n")
P("| Transactions | Falcon block (MB) | Falcon Zstd CR | Falcon Zstd saving % | Falcon Snappy saving % | ECDSA block (MB) | ECDSA Zstd CR | ECDSA Zstd saving % | ECDSA Snappy saving % | PQ-DPoL Fig 2 (%) | Eq 3.56 projection (%) |")
P("|---|---|---|---|---|---|---|---|---|---|---|")
for x in range(10000, 100001, 10000):
    P(f"| {x:,} | {st.mean(g('falcon','txs',x,'raw_bytes'))/1e6:.1f} | {ms(g('falcon','txs',x,'zstd_cr'),'.4f')} | "
      f"{ms(g('falcon','txs',x,'zstd_saving'))} | {ms(g('falcon','txs',x,'snappy_saving'))} | "
      f"{st.mean(g('ecdsa','txs',x,'raw_bytes'))/1e6:.2f} | {ms(g('ecdsa','txs',x,'zstd_cr'),'.4f')} | "
      f"{ms(g('ecdsa','txs',x,'zstd_saving'))} | {ms(g('ecdsa','txs',x,'snappy_saving'))} | {PQ[x]} | {proj(x):.2f} |")

P("\n## Part 3: the real block sizes of the 3-19 tx sweep\n")
sim = {}
for tx in range(3, 20):
    raw, sv, cr = [], [], []
    for d in sorted(glob.glob(os.path.join(R4, "runs", "sweep", f"tx{tx}_s*"))):
        r = [list(map(float, l)) for l in csv.reader(open(os.path.join(d, "blocks.csv"))) if len(l) == 15]
        if r:
            raw.append(st.mean(x[3] for x in r)); cr.append(st.mean(x[5] for x in r)); sv.append(st.mean(x[6] for x in r))
    sim[tx] = (raw, cr, sv)
P("The simulator compresses every finalised block with libzstd level 3 (`CompressBlock`). The **Simulator** columns are its own measurement in the round-4 sweep runs (Falcon, full signatures; mean over 10 seeds of the per-run mean over all rows). The other columns are this script's measurement on blocks of the same transaction count. ECDSA blocks of these sizes are given for comparison (the sweep itself is Falcon only).\n")
P("| Tx | Simulator block (B) | Simulator Zstd CR | Simulator Zstd saving % | Script Falcon block (B) | Falcon Zstd saving % | Falcon Snappy saving % | ECDSA block (B) | ECDSA Zstd saving % | ECDSA Snappy saving % |")
P("|---|---|---|---|---|---|---|---|---|---|")
for tx in range(3, 20):
    raw, cr, sv = sim[tx]
    sc = (f"{ms(raw,'.0f')} | {ms(cr,'.4f')} | {ms(sv)}" if raw else "(runs pending) | | ")
    P(f"| {tx} | {sc} | {st.mean(g('falcon','sweep',tx,'raw_bytes')):,.0f} | {ms(g('falcon','sweep',tx,'zstd_saving'))} | "
      f"{ms(g('falcon','sweep',tx,'snappy_saving'))} | {st.mean(g('ecdsa','sweep',tx,'raw_bytes')):,.0f} | "
      f"{ms(g('ecdsa','sweep',tx,'zstd_saving'))} | {ms(g('ecdsa','sweep',tx,'snappy_saving'))} |")

fz = [st.mean(g('falcon', 'bytes', x, 'zstd_saving')) for x in range(10000, 100001, 10000)]
fs = [st.mean(g('falcon', 'bytes', x, 'snappy_saving')) for x in range(10000, 100001, 10000)]
ez = [st.mean(g('ecdsa', 'bytes', x, 'zstd_saving')) for x in range(10000, 100001, 10000)]
es = [st.mean(g('ecdsa', 'bytes', x, 'snappy_saving')) for x in range(10000, 100001, 10000)]
P("\n## Findings\n")
P("1. **Falcon blocks barely compress, at any size.**")
P(f"   - From 10 kB to 100 kB, Zstd saves {min(fz):.1f}-{max(fz):.1f} % and Snappy {min(fs):.2f}-{max(fs):.2f} % (Snappy's CR is about 1.000).")
P(f"   - At 10k-100k transactions (7-72 MB), Zstd saves {st.mean(g('falcon','txs',10000,'zstd_saving')):.2f}-{st.mean(g('falcon','txs',100000,'zstd_saving')):.2f} %.")
P("   - The only compressible part is the short text fields (ids, offsets, timestamps, payload). 666 of the roughly 720 bytes in each transaction are signature, and the signature is incompressible.")
P("2. **ECDSA blocks compress moderately.**")
P(f"   - At 10-100 kB, Zstd saves {min(ez):.1f}-{max(ez):.1f} % and Snappy {min(es):.1f}-{max(es):.1f} %.")
P("   - The text fields are about half of a 119-byte ECDSA transaction.")
P("3. **There is no saturation curve in data size.**")
P("   - Above about 10 kB the saving is flat within 1.5 pp, in bytes and in transactions alike.")
P("   - It rises only for the very small blocks of the 3-19 tx sweep: below about 2 kB for ECDSA (3-20 %), and Falcon blocks of 3-5 tx are slightly *expanded* (CR > 1).")
P("4. **The comparison with PQ-DPoL does not hold for blocks like ours.**")
P("   - PQ-DPoL's 20.5-42.1 % (Snappy, on their own transaction data) cannot be reproduced on Falcon-signed blocks, where Snappy saves about 0 %.")
P("   - The thesis's Eq 3.56 curve (23.7 % -> 52.7 %) is a fit to PQ-DPoL's points scaled by an lzbench factor. It does not describe these blocks in any encoding.")
P("5. **What the thesis can say.**")
P("   - Measured Zstd level 3 on full-signature Falcon-512 blocks saves about 2-4 % of storage and replication bandwidth.")
P("   - Compression does not offset Falcon's signature overhead: a compressed Falcon block is still about 6 times the size of an uncompressed ECDSA block holding the same transactions.")
open(os.path.join(R4, "COMPRESSION.md"), "w").write("\n".join(o) + "\n")
print("\n".join(o[-20:]))
