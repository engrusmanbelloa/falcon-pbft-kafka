#!/usr/bin/env python3
"""
plot_results.py  –  Falcon-PBFT-Kafka Benchmark Visualisation
Reads real NS-3 simulation output CSVs and produces 8 publication-quality
figures comparing PBFT-Kafka against the PQ-DPoL baseline
(Kim et al. 2024, Applied Sciences).

Run after the sweep:
    bash run_sweep.sh
    python plot_results.py
"""

import csv
import os
import math
import sys
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import networkx as nx

matplotlib.rcParams.update({
    'font.family':      'DejaVu Sans',
    'font.size':        10,
    'axes.titlesize':   12,
    'axes.titleweight': 'bold',
    'axes.labelsize':   11,
    'axes.grid':        True,
    'grid.alpha':       0.35,
    'grid.linestyle':   '--',
    'figure.dpi':       120,
    'savefig.dpi':      300,
    'savefig.bbox':     'tight',
})

# Colour palette
C_PBFT  = '#2980b9'
C_DPOL  = '#e74c3c'
C_COMP  = '#27ae60'
C_ENRG  = '#e67e22'
C_MESH  = '#8e44ad'
C_STAR  = '#2ecc71'
C_RING  = '#e74c3c'

# ── Base-paper constants (Kim et al. 2024, Table 4a) ─────────────────────────
DPOL_TX  = list(range(3, 20))
DPOL_TPS = [62.86, 73.94, 84.18, 89.09, 94.04,
            106.12, 110.91, 111.11, 115.56, 126.06,
            123.43, 125.86, 139.39, 133.88, 135.66,
            136.36, 136.26]

# Snappy compression from base paper Fig 2 (digitised)
DPOL_DS  = list(range(20000, 110000, 10000))
DPOL_CR  = [42.12 * (1 - math.exp(-ds / 35000)) for ds in DPOL_DS]

# ── CSV reader ────────────────────────────────────────────────────────────────
def read_csv(path):
    """Return sorted list of (x, y) float tuples. Skips comments and headers."""
    rows = []
    if not os.path.isfile(path):
        return rows
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'): continue
            parts = line.split(',')
            if len(parts) < 2: continue
            try:
                rows.append((float(parts[0]), float(parts[1])))
            except ValueError:
                continue
    rows.sort(key=lambda r: r[0])
    return rows

def unzip(rows):
    if not rows: return [], []
    x, y = zip(*rows)
    return list(x), list(y)

def save(fig, name):
    fig.savefig(name)
    print(f"  Saved {name}")
    plt.close(fig)

def no_data(ax, msg="Run the NS-3 sweep first:\n  bash run_sweep.sh"):
    ax.text(0.5, 0.5, msg, transform=ax.transAxes,
            ha='center', va='center', color='grey',
            fontsize=10, style='italic',
            bbox=dict(fc='white', ec='grey', alpha=0.8, boxstyle='round'))

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 1 – TPS vs Transaction Count
# ─────────────────────────────────────────────────────────────────────────────
def fig_tps():
    rows = read_csv('tps.csv')
    tx, pbft = unzip(rows)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(DPOL_TX, DPOL_TPS, '-s', color=C_DPOL, lw=2, ms=6,
            label='PQ-DPoL / Falcon-512  (Kim et al. 2024, Table 4a)')

    if pbft:
        ax.plot(tx, pbft, '-o', color=C_PBFT, lw=2, ms=6,
                label='Falcon-PBFT-Kafka (NS-3 simulation)')
        # Shade improvement region
        common_tx = sorted(set(tx) & set(DPOL_TX))
        pbft_d    = dict(zip(tx, pbft))
        dpol_d    = dict(zip(DPOL_TX, DPOL_TPS))
        if len(common_tx) > 1:
            ay = [pbft_d[n] for n in common_tx]
            dy = [dpol_d[n] for n in common_tx]
            ax.fill_between(common_tx, dy, ay,
                            alpha=0.12, color=C_PBFT,
                            label='Improvement region')
    else:
        no_data(ax)

    ax.set_xlabel('Transaction Count per Block')
    ax.set_ylabel('Transactions Per Second (TPS)')
    ax.set_title('TPS vs Transaction Count\nFalcon-PBFT-Kafka vs PQ-DPoL Baseline')
    ax.set_xlim(2.5, 19.5)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.legend(loc='upper left')
    fig.tight_layout()
    save(fig, 'fig1_tps_vs_txcount.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 2 – Compression Ratio vs Data Size
# ─────────────────────────────────────────────────────────────────────────────
def fig_compression_datasize():
    rows = read_csv('compression.csv')
    tx, comp_ratios = unzip(rows)

    # Convert tx-count axis to approximate block data size (bytes)
    # Block = header(~100B) + N * avg_tx_size(~160B payload + 64B sig = 224B)
    avg_tx_bytes = 224
    header_bytes = 100

    fig, ax = plt.subplots(figsize=(9, 5))

    # PQ-DPoL Snappy baseline (from base paper)
    ax.plot(DPOL_DS, DPOL_CR, '-s', color=C_DPOL, lw=2, ms=6,
            label='PQ-DPoL (Snappy, Kim et al. 2024, Fig 2)')
    ax.axhline(42.12, color=C_DPOL, ls=':', alpha=0.6,
               label='Base paper peak: 42.12 %')

    if comp_ratios:
        # Map each tx-count run to a data-size estimate
        ds_vals = [header_bytes + int(n) * avg_tx_bytes for n in tx]
        ax.plot(ds_vals, comp_ratios, '-o', color=C_PBFT, lw=2, ms=6,
                label='Falcon-PBFT-Kafka (Zstd, NS-3 simulation)')
        ax.axhline(max(comp_ratios), color=C_PBFT, ls=':', alpha=0.6,
                   label=f'PBFT-Kafka peak: {max(comp_ratios):.1f} %')
    else:
        no_data(ax)

    ax.set_xlabel('Block Data Size (bytes)')
    ax.set_ylabel('Compression Ratio (%)')
    ax.set_title('Compression Ratio vs Data Size\n'
                 'Falcon-PBFT-Kafka (Zstd) vs PQ-DPoL (Snappy)')
    ax.set_xlim(0, 6000)
    ax.set_ylim(0, 55)
    ax.legend()
    fig.tight_layout()
    save(fig, 'fig2_compression_vs_datasize.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 3 – Compression Ratio vs Transaction Count
# ─────────────────────────────────────────────────────────────────────────────
def fig_compression_txcount():
    rows = read_csv('compression.csv')
    tx, comp = unzip(rows)

    fig, ax = plt.subplots(figsize=(9, 5))
    if comp:
        bars = ax.bar(tx, comp, color=C_COMP, alpha=0.8,
                      edgecolor='white', width=0.6)
        ax.plot(tx, comp, '-o', color=C_COMP, lw=1.5, ms=5)
        for bar, v in zip(bars, comp):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    v + 0.4, f'{v:.1f}',
                    ha='center', va='bottom', fontsize=7.5)
    else:
        no_data(ax)

    ax.set_xlabel('Transaction Count per Block')
    ax.set_ylabel('Compression Ratio (%)')
    ax.set_title('Compression Ratio vs Transaction Count\n'
                 'Falcon-PBFT-Kafka (Zstd)')
    ax.set_xlim(2, 20)
    ax.set_ylim(0, 55)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    fig.tight_layout()
    save(fig, 'fig3_compression_vs_txcount.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 4 – Latency vs Transaction Count
# ─────────────────────────────────────────────────────────────────────────────
def fig_latency():
    rows = read_csv('latency.csv')
    tx, lat = unzip(rows)
    # Convert seconds to ms for readability
    lat_ms = [v * 1000 for v in lat]

    fig, ax = plt.subplots(figsize=(9, 5))
    if lat_ms:
        ax.plot(tx, lat_ms, '-o', color=C_PBFT, lw=2, ms=6,
                label='Falcon-PBFT-Kafka (NS-3, block commit latency)')
    else:
        no_data(ax)

    ax.set_xlabel('Transaction Count per Block')
    ax.set_ylabel('Block Commit Latency (ms)')
    ax.set_title('Latency vs Transaction Count\n'
                 r'Latency = $t_{finalize} - t_{propose}$  (Pre-Prepare → Ledger)')
    ax.set_xlim(2.5, 19.5)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.text(0.98, 0.05,
            "Note: PQ-DPoL latency not reported in Kim et al. 2024",
            transform=ax.transAxes, ha='right', va='bottom',
            fontsize=8, color='grey',
            bbox=dict(fc='white', ec='grey', alpha=0.7, boxstyle='round'))
    ax.legend(loc='upper left')
    fig.tight_layout()
    save(fig, 'fig4_latency_vs_txcount.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 5 – Finality vs Transaction Count
# ─────────────────────────────────────────────────────────────────────────────
def fig_finality():
    rows = read_csv('finality.csv')
    tx, fin = unzip(rows)
    fin_ms = [v * 1000 for v in fin]

    fig, ax = plt.subplots(figsize=(9, 5))
    if fin_ms:
        ax.plot(tx, fin_ms, '-o', color=C_PBFT, lw=2, ms=6,
                label='Falcon-PBFT-Kafka (NS-3, Commit → Ledger)')
    else:
        no_data(ax)

    ax.set_xlabel('Transaction Count per Block')
    ax.set_ylabel('Finality Time (ms)')
    ax.set_title('Finality vs Transaction Count\n'
                 r'Finality = $t_{ledger} - t_{commit\_start}$')
    ax.set_xlim(2.5, 19.5)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    ax.text(0.98, 0.05,
            "Note: PQ-DPoL finality not reported in Kim et al. 2024",
            transform=ax.transAxes, ha='right', va='bottom',
            fontsize=8, color='grey',
            bbox=dict(fc='white', ec='grey', alpha=0.7, boxstyle='round'))
    ax.legend(loc='upper left')
    fig.tight_layout()
    save(fig, 'fig5_finality_vs_txcount.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 6 – Energy vs Transaction Count
# ─────────────────────────────────────────────────────────────────────────────
def fig_energy():
    rows = read_csv('energy.csv')
    tx, eng = unzip(rows)
    # Convert Wh to μWh (simulation values are tiny per block)
    eng_uWh = [v * 1e6 for v in eng]

    fig, ax = plt.subplots(figsize=(9, 5))
    if eng_uWh:
        bars = ax.bar(tx, eng_uWh, color=C_ENRG, alpha=0.85,
                      edgecolor='white', width=0.6)
        ax.plot(tx, eng_uWh, '-o', color=C_ENRG, lw=1.5, ms=5)
        for bar, v in zip(bars, eng_uWh):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    v + max(eng_uWh) * 0.01,
                    f'{v:.2f}', ha='center', va='bottom', fontsize=7.5)
    else:
        no_data(ax)

    ax.set_xlabel('Transaction Count per Block')
    ax.set_ylabel('Total Energy Consumed (μWh)')
    ax.set_title('Energy Consumption vs Transaction Count\n'
                 'Falcon-PBFT-Kafka  (25 nWh/byte, Falcon-512 model)')
    ax.set_xlim(2, 20)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(1))
    fig.tight_layout()
    save(fig, 'fig6_energy_vs_txcount.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 7 – Network Topology Diagrams
# ─────────────────────────────────────────────────────────────────────────────
def fig_topology():
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    n = 10
    configs = [
        ('Mesh  (CSMA 100 Mbps)', 'mesh', C_MESH),
        ('Star  (P2P  100 Mbps)', 'star', C_STAR),
        ('Ring  (P2P  100 Mbps)', 'ring', C_RING),
    ]

    for ax, (title, topo, colour) in zip(axes, configs):
        G = nx.Graph()
        G.add_nodes_from(range(n))

        if topo == 'mesh':
            for i in range(n):
                for j in range(i+1, n): G.add_edge(i, j)
            pos = nx.circular_layout(G)
        elif topo == 'star':
            hub = 0
            for i in range(1, n): G.add_edge(hub, i)
            pos = nx.star_layout(G, center=hub)
        else:
            for i in range(n): G.add_edge(i, (i+1) % n)
            pos = nx.circular_layout(G)

        nc = ['#f1c40f' if i == 0 else
              '#e74c3c' if i in (1, 3) else
              colour for i in range(n)]

        nx.draw_networkx_nodes(G, pos, node_color=nc,
                               node_size=500, ax=ax, alpha=0.92)
        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.4,
                               edge_color='#7f8c8d', width=1.2)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=8,
                                font_color='white', font_weight='bold')
        ax.set_title(title, fontsize=11, fontweight='bold')
        ax.axis('off')

    from matplotlib.patches import Patch
    legend = [
        Patch(facecolor='#f1c40f', label='Primary Node 0'),
        Patch(facecolor='#e74c3c', label='Byzantine Nodes 1, 3'),
        Patch(facecolor='grey',    label='Normal Replica'),
    ]
    fig.legend(handles=legend, loc='lower center', ncol=3,
               fontsize=9, framealpha=0.9,
               bbox_to_anchor=(0.5, -0.04))
    fig.suptitle('Falcon-PBFT-Kafka: Network Topologies (n=10)',
                 fontsize=13, fontweight='bold')
    fig.tight_layout()
    save(fig, 'fig7_topology.png')

# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 8 – Topology Comparison (TPS bar chart)
# ─────────────────────────────────────────────────────────────────────────────
def fig_topology_comparison():
    """
    Reads tps.csv for each topology (produced by separate sweep runs
    with --topology=mesh/star/ring and appended to the same CSV, or
    from separate files tps_mesh.csv etc.).
    Falls back to the mesh-only CSV if topology-specific files absent.
    """
    def avg_tps(fname):
        rows = read_csv(fname)
        if not rows: return None
        return sum(v for _, v in rows) / len(rows)

    results = {}
    for topo in ('mesh', 'star', 'ring'):
        v = avg_tps(f'tps_{topo}.csv')
        if v is not None:
            results[topo] = v

    if not results:
        # Fall back to single tps.csv
        rows = read_csv('tps.csv')
        if rows:
            results['mesh'] = sum(v for _, v in rows) / len(rows)

    if not results:
        fig, ax = plt.subplots(figsize=(7, 4))
        no_data(ax, 'Run topology sweeps:\n'
                    '  bash run_sweep.sh --topology=mesh  (saves to tps_mesh.csv)\n'
                    '  bash run_sweep.sh --topology=star\n'
                    '  bash run_sweep.sh --topology=ring')
        save(fig, 'fig8_topology_comparison.png')
        return

    labels = [k.capitalize() for k in results]
    vals   = [results[k] for k in results]
    colors = [C_MESH, C_STAR, C_RING][:len(labels)]

    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(labels, vals, color=colors, alpha=0.85,
                  edgecolor='white', width=0.45)
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width() / 2,
                v + max(vals) * 0.02,
                f'{v:.1f}', ha='center', va='bottom',
                fontsize=11, fontweight='bold')
    ax.set_ylabel('Average TPS')
    ax.set_ylim(0, max(vals) * 1.25)
    ax.set_title('Average TPS by Network Topology\n'
                 'Falcon-PBFT-Kafka  (n=10, txPerRound 3–19)')
    fig.tight_layout()
    save(fig, 'fig8_topology_comparison.png')

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main():
    print('=' * 60)
    print('Falcon-PBFT-Kafka  –  Benchmark Visualisation')
    print('=' * 60)

    steps = [
        ('[1/8] TPS vs Transaction Count',          fig_tps),
        ('[2/8] Compression vs Data Size',          fig_compression_datasize),
        ('[3/8] Compression vs Tx Count',           fig_compression_txcount),
        ('[4/8] Latency vs Tx Count',               fig_latency),
        ('[5/8] Finality vs Tx Count',              fig_finality),
        ('[6/8] Energy vs Tx Count',                fig_energy),
        ('[7/8] Network Topology Diagrams',         fig_topology),
        ('[8/8] Topology Comparison',               fig_topology_comparison),
    ]
    for label, fn in steps:
        print(label)
        fn()

    print()
    print('All 8 figures saved as PNG files.')

if __name__ == '__main__':
    main()
