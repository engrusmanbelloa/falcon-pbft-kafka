#!/usr/bin/env python3
"""Round 4 figures (old figure folders untouched).

  thesis-results/round4/figures/receipt_anchored/   every Chapter 4 figure,
        finality / TPS / latency as logged (t3 = node's receipt)
  thesis-results/round4/figures/proposal_anchored/  the same figures with the
        proposal-anchored columns (t3 = primary's proposal, Eq 3.57)
In both, Figure 4.7 is replaced by the measured compression against data size
in BYTES (left) and, for reference, against transactions with PQ-DPoL's Fig 2
points (right; PQ-DPoL's own axis is "Data Size (Transactions)").

usage: MPLBACKEND=Agg python3 scratch/qchain/plot_round4.py
"""
import importlib.util
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R4 = os.path.join(ROOT, "thesis-results", "round4")
COMP = os.path.join(R4, "compression_measured.csv")

spec = importlib.util.spec_from_file_location("pr", os.path.join(ROOT, "plot-results.py"))
pr = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
spec.loader.exec_module(pr)

PQ_X = [10000, 20000, 30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000]
PQ_Y = [20.5, 28.0, 34.1, 38.5, 40.8, 41.2, 40.9, 42.12, 41.5, 42.0]  # plot-results.py digitisation


def fig_4_7_bytes():
    d = pd.read_csv(COMP)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 6))
    sty = {"falcon": ("tab:red", "Falcon-512 (666 B, binary)"),
           "ecdsa": ("gray", "ECDSA (64 B, binary)")}
    for enc, (col, lab) in sty.items():
        g = d[(d.encoding == enc) & (d.axis == "bytes")].groupby("x")
        x = g.raw_bytes.mean()
        for key, mk, ls, alg in (("zstd_saving", "o", "-", "Zstd-3"), ("snappy_saving", "x", ":", "Snappy")):
            a1.errorbar(x, g[key].mean(), yerr=g[key].std(), marker=mk, ls=ls, color=col,
                        capsize=3, label=f"{alg}: {lab}")
        s = d[(d.encoding == enc) & (d.axis == "sweep")].groupby("x")
        a1.scatter(s.raw_bytes.mean(), s.zstd_saving.mean(), marker="^", color=col, s=25,
                   label=f"Zstd-3: {lab}, 3-19 tx sweep blocks")
        t = d[(d.encoding == enc) & (d.axis == "txs")].groupby("x")
        for key, mk, ls, alg in (("zstd_saving", "o", "-", "Zstd-3"), ("snappy_saving", "x", ":", "Snappy")):
            a2.plot(t[key].mean().index, t[key].mean(), marker=mk, ls=ls, color=col, label=f"{alg}: {lab}")
    a1.set_xscale("log")
    a1.set_title("Measured storage saving vs data size (bytes)", fontweight="bold")
    a1.set_xlabel("Serialised block size (bytes, log scale)")
    a1.set_ylabel("Storage saving (%)  [= 100 (1 - CR)]")
    a1.set_ylim(-2, 50)
    a1.grid(True, linestyle="--", alpha=0.6)
    a1.legend(fontsize=7, loc="upper left")
    a2.plot(PQ_X, PQ_Y, "bx--", label="PQ-DPoL Fig 2 (Kim et al., 2024), reported")
    S = np.array(PQ_X)
    a2.plot(S, 52.74 * (1 - np.exp(-S / 16807)), "k--", label="Eq 3.64 projection (thesis)")
    a2.set_title("For reference: vs transactions (PQ-DPoL's axis)", fontweight="bold")
    a2.set_xlabel("Data size (transactions per block)")
    a2.set_ylabel("Storage saving (%)")
    a2.set_xticks(PQ_X)
    a2.set_xticklabels([f"{int(v/1000)}k" for v in PQ_X])
    a2.set_ylim(-2, 60)
    a2.grid(True, linestyle="--", alpha=0.6)
    a2.legend(fontsize=7, loc="center right")
    plt.tight_layout()
    pr.show_and_wait(fig)


pr.plot_compression_vs_size = fig_4_7_bytes
for anchor in ("receipt", "proposal"):
    pr.regenerate_all(os.path.join(R4, f"pooled_{anchor}"),
                      os.path.join(R4, "figures", f"{anchor}_anchored"))
    os.chdir(ROOT)
    fd = os.path.join(R4, "figures", f"{anchor}_anchored")
    src = os.path.join(fd, "fig_4_7_compression_projected.png")
    if os.path.exists(src):
        os.replace(src, os.path.join(fd, "fig_4_7_compression_vs_bytes.png"))
    print(anchor, sorted(os.listdir(os.path.join(R4, "figures", f"{anchor}_anchored"))))
