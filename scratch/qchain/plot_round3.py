#!/usr/bin/env python3
"""Round 3 figures into thesis-results/round3/figures/ (old figures untouched).

  fig_4_4_energy.png              Fig 4.4 in uWh (plot-results.py plot_energy,
                                  data: thesis-results/pooled, unchanged runs)
  fig_4_6_signature_overhead.png  Fig 4.6 from the round-3 Falcon/ECDSA runs
                                  (fragmentation + full signatures)
  fig_4_6b_finality.png           Falcon vs ECDSA finality, receipt-anchored
                                  and anchored at t3, with fragments per block
  fig_4_7_compression_measured.png  Eq 3.64 projection vs measured Zstd/Snappy
                                  in three encodings (compression_measured.csv)

usage: MPLBACKEND=Agg python3 scratch/qchain/plot_round3.py
"""
import importlib.util, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R3 = os.path.join(ROOT, "thesis-results", "round3")
FIG = os.path.join(R3, "figures")
os.makedirs(FIG, exist_ok=True)

spec = importlib.util.spec_from_file_location("pr", os.path.join(ROOT, "plot-results.py"))
pr = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]          # plot-results.py must not see our arguments
spec.loader.exec_module(pr)
pr.OUT_DIR = FIG


def run(name, fn, *a):
    pr._FIG_NAME = name
    fn(*a)


# Fig 4.4: same data as before (thesis-results/pooled), now in uWh
os.chdir(os.path.join(ROOT, "thesis-results", "pooled"))
run("fig_4_4_energy", pr.plot_energy, pr.load_data(pr.FILE_PQ_DPOL, "tx_count"))

# Fig 4.6: round-3 pooled data
os.chdir(os.path.join(R3, "pooled"))
run("fig_4_6_signature_overhead", pr.plot_signature_overhead,
    pr.load_data(pr.FILE_SIGNATURE_ECDSA, "tx_count"),
    pr.load_data(pr.FILE_FALCON_BASELINE, "tx_count"))

# Fig 4.6b: finality two ways (per-seed means from analyze_round3.metrics)
sys.path.insert(0, os.path.dirname(__file__))
import glob, statistics as st
spec2 = importlib.util.spec_from_file_location("ar", os.path.join(os.path.dirname(__file__), "analyze_round3.py"))
ar = importlib.util.module_from_spec(spec2)
sys.argv = [sys.argv[0], os.path.join(R3, "runs"), os.path.join(ROOT, "thesis-results", "runs"), R3]
spec2.loader.exec_module(ar)
fig, axs = plt.subplots(1, 2, figsize=(14, 6))
for sc, col, mk in (("falcon", "tab:red", "s"), ("ecdsa", "gray", "o")):
    xs, rec, t3, fr = [], [], [], []
    for tx in ar.SIZES:
        rs = ar.D[(3, sc, tx)]
        if ar.blocked(rs):
            continue
        xs.append(tx)
        rec.append(ar.vals(rs, "finality"))
        t3.append(ar.vals(rs, "fin_t3"))
    lab = "Falcon-512" if sc == "falcon" else "ECDSA"
    for ax, data, ttl in ((axs[0], rec, "receipt-anchored (as logged)"), (axs[1], t3, "anchored at proposal t3 (Eq 3.57)")):
        ax.errorbar(xs, [st.mean(v) for v in data], yerr=[st.stdev(v) for v in data],
                    marker=mk, color=col, capsize=3, label=lab)
        ax.set_title(f"Finality, {ttl}", fontweight="bold")
        ax.set_xlabel("Transaction Count per Block")
        ax.set_ylabel("Finality (ms)")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend()
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig_4_6b_finality.png"), dpi=150)
plt.close(fig)

# Fig 4.7 (measured): projection vs measured
m = pd.read_csv(os.path.join(R3, "compression_measured.csv"))
m = m[m.tx >= 10000]
fig, ax = plt.subplots(figsize=(10, 6))
p = m[m.encoding == "hex"]
ax.plot(p.tx, p.eq358_saving_pct, "k--", lw=2, label="Eq 3.64 projection (thesis Fig 4.7)")
sty = {"hex": ("tab:blue", "Hex surrogate (as simulated)"),
       "falcon": ("tab:red", "Binary Falcon-512, 666 B"),
       "ecdsa": ("gray", "Binary ECDSA, 64 B")}
for enc, (col, lab) in sty.items():
    q = m[m.encoding == enc]
    ax.plot(q.tx, q.zstd_saving_pct, marker="o", color=col, lw=2, label=f"Zstd-3: {lab}")
    ax.plot(q.tx, q.snappy_saving_pct, marker="x", color=col, ls=":", label=f"Snappy: {lab}")
ax.set_title("Storage Saving vs Block Size: Measured vs Projected", fontsize=12, fontweight="bold")
ax.set_xlabel("Transactions per Block")
ax.set_ylabel("Storage Saving (%)")
ax.set_xticks(p.tx)
ax.set_xticklabels([f"{int(s/1000)}k" for s in p.tx])
ax.set_ylim(-2, 60)
ax.grid(True, linestyle="--", alpha=0.6)
ax.legend(fontsize=8, loc="center right")
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig_4_7_compression_measured.png"), dpi=150)
plt.close(fig)
print(sorted(os.listdir(FIG)))
