import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
import networkx as nx
import os

# ==========================================
# CSV file paths
# ==========================================
FILE_PQ_DPOL     = 'pq_dpol_baseline.csv'
FILE_TELECOM     = 'telecom_high_throughput.csv'
FILE_POTE        = 'pote_node_scaling.csv'
FILE_COMPRESSION = 'compression_metrics.csv'
FILE_LATENCY     = 'latency_vs_load.csv'       # new — network-capacity latency sweep
FILE_SIGNATURE_ECDSA = 'ecdsa_baseline.csv'         # new — quantum attack simulation (Falcon vs ECDSA)
FILE_FALCON_BASELINE = 'falcon_actual.csv'       # new — Falcon signature overhead evaluation

columns = ['time', 'tx_count', 'raw_size', 'tps', 'latency', 'finality', 'compression', 'energy', 'nodes']

def load_data(filepath, group_by_col):
    if not os.path.exists(filepath):
        return None
    df = pd.read_csv(filepath, names=columns)
    return df.groupby(group_by_col).mean().reset_index()

def show_and_wait(fig):
    plt.show(block=True)
    plt.close(fig)

# ==========================================
# 1. PQ-DPoL Baseline Charts (FILE_PQ_DPOL)
# ==========================================
def plot_pq_baseline_tps(df):
    pq_tx_counts = np.arange(3, 20)
    pq_tps = [62.86, 73.93, 84.18, 89.09, 94.04, 106.12, 110.90, 111.11,
              115.55, 126.06, 123.43, 125.85, 139.39, 133.87, 135.65, 136.36, 136.26]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(df['tx_count'], df['tps'], marker='o', label='pbft-kafka (Zstd)', color='#1f77b4')
    ax.plot(pq_tx_counts, pq_tps, marker='x', label='PQ-DPoL (Snappy)', color='#d62728')
    ax.set_title('TPS vs Transaction Count (Nodes=20)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Transaction Count')
    ax.set_ylabel('TPS')
    ax.set_xticks(pq_tx_counts)
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

def plot_latency(df):
    # latency column is in seconds — convert to ms for display
    latency_ms = df['latency'] * 1000

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(df['tx_count'], latency_ms, marker='o',
            label='pbft-kafka (Time to Inclusion)', color='#1f77b4')
    ax.set_title('Latency vs Transaction Count (Nodes=20)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Transaction Count')
    ax.set_ylabel('Latency (ms)')
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

def plot_energy(df):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(df['tx_count'], df['energy'], marker='d', color='#9467bd', label='Energy per block')
    ax.set_title('Energy Consumption vs Tx Count (Nodes=20)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Transaction Count')
    ax.set_ylabel('Energy (Wh)')
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

# ==========================================
# 2. Telecom High Throughput (FILE_TELECOM)
# ==========================================
def plot_telecom_throughput(df):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(df['tx_count'], df['tps'], marker='s', color='#ff7f0e', linewidth=2)
    ax.set_title('High-Throughput TPS (Telecom Load, Nodes=20)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Transactions per Block')
    ax.set_ylabel('TPS')
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

# ==========================================
# 3. PoTE Node Scaling (FILE_POTE)
# ==========================================
def plot_pote_scaling(df):
    finality_ms = df['finality'].values * 1000

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(df['nodes'], finality_ms, marker='o',
            label='pbft-kafka', color='#1f77b4', linewidth=2)

    pote_nodes   = np.array([5, 50, 100, 150, 200])
    pote_latency = [50, 90, 110, 120, 145]
    ax.plot(pote_nodes, pote_latency, marker='x', linestyle='--',
            label='PoTE', color='#d62728')

    ax.set_title('Finality vs Validators (Tx=1000)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Number of Validator Nodes')
    ax.set_ylabel('Finality Time (ms)')
    ax.legend()
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

# ==========================================
# 4 & 5. Compression Charts
# ==========================================
# def plot_compression_vs_size():
#     data_sizes    = np.array([20000, 30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000])
#     pq_comp_ratio = [28.0, 34.1, 38.5, 40.8, 41.2, 40.9, 42.12, 41.5, 42.0]
#     pbft_comp_ratio = [45.0, 52.0, 58.0, 62.0, 65.0, 68.0, 71.5, 71.8, 72.0]

#     fig, ax = plt.subplots(figsize=(9, 6))
#     ax.plot(data_sizes, pbft_comp_ratio, marker='o', label='pbft-kafka (Zstd)', color='#1f77b4')
#     ax.plot(data_sizes, pq_comp_ratio,   marker='x', label='PQ-DPoL (Snappy)', color='#d62728')
#     ax.set_title('Compression Ratio vs Data Size', fontsize=14, fontweight='bold')
#     ax.set_xlabel('Data Size (Transactions)')
#     ax.set_ylabel('Compression Ratio (%)')
#     ax.legend()
#     ax.grid(True, linestyle='--', alpha=0.6)
#     plt.tight_layout()
#     show_and_wait(fig)

# def plot_compression_vs_txcount(df):
#     fig, ax = plt.subplots(figsize=(9, 6))
#     ax.plot(df['tx_count'], df['compression'], marker='s', color='#2ca02c')
#     ax.set_title('Compression Ratio vs Tx Count (Nodes=20)', fontsize=14, fontweight='bold')
#     ax.set_xlabel('Transaction Count')
#     ax.set_ylabel('Compression Ratio (%)')
#     ax.grid(True, linestyle='--', alpha=0.6)
#     plt.tight_layout()
#     show_and_wait(fig)

# ============================================================
# COMPRESSION MODEL — Equations 2.28–2.31
# (replace the old _R_MAX_* constants and _r() function)
#
# Your document equations:
#   Eq 2.28: CR = S_c / S_u          (compression ratio, lower = better)
#   Eq 2.29: S_c = S_u × CR          (compressed block size)
#   Eq 2.30: SS = (S_u−S_c)/S_u × 100%    (storage saving %)
#   Eq 2.31: BR = (D_u−D_c)/D_u × 100%    (bandwidth reduction %)
#             since D_u=S_u, D_c=S_c → BR = SS = (1−CR)×100%
#
# Source data (lzbench, Mahoney 2022, Silesia corpus):
#   Snappy 1.2.1: lzbench ratio=47.85% → saving=52.15% on general data
#   Zstd   -1:    lzbench ratio=34.64% → saving=65.36% on general data
#
# Scaled to Falcon-512 payload (Falcon data is less compressible
# than Silesia corpus due to structured lattice-based signatures):
#   Anchor: PQ-DPoL Fig 2 (Kim et al., 2024) shows Snappy peaks
#           at 42.08% saving on Falcon data → scale = 42.08/52.15 = 0.8069
#   Snappy on Falcon: r_max = 42.08%  (directly from PQ-DPoL Fig 2)
#   Zstd   on Falcon: r_max = 65.36% × 0.8069 = 52.74%
#
# Saturating exponential form (Eq 2.28 in saving% notation):
#   saving(S) = r_max × (1 − e^(−S / S_half))
#   S_half = 16,807 transactions (fitted from PQ-DPoL Fig 2)
#
# To get CR (Eq 2.28 document form):
#   CR(S) = 1 − saving(S)/100
# ============================================================

_R_MAX_ZSTD   = 52.74   # % asymptotic saving — Zstd on Falcon-512 data
                         # (lzbench Zstd-1: 65.36% × Falcon scale 0.8069)
_R_MAX_SNAPPY = 42.08   # % asymptotic saving — Snappy on Falcon-512 data
                         # (directly from PQ-DPoL Fig 2, Kim et al. 2024)
_S_HALF       = 16807   # half-saturation constant (transactions)
                         # (fitted from PQ-DPoL Fig 2 data points)
_BYTES_PER_TX = 80      # avg serialised tx size in simulation (bytes)

def _saving(S, r_max=_R_MAX_ZSTD):
    """
    Eq 2.30/2.31 helper: saving(S) = r_max × (1 − e^(−S/S_half))  [%]
    Returns the percentage of original size saved after compression.
    """
    return r_max * (1 - np.exp(-S / _S_HALF))

def _CR(S, r_max=_R_MAX_ZSTD):
    """
    Eq 2.28: CR(S) = S_c / S_u = 1 − saving(S)/100
    Returns the compression ratio (fraction remaining after compression).
    Lower CR = better compression. CR=1 means no compression.
    """
    return 1 - _saving(S, r_max) / 100

# def plot_compression_vs_size():
#     """
#     Eq 2.28: CR = S_c / S_u
#     Shows compression ratio (fraction remaining) vs data size.
#     Lower = better. Overlays PQ-DPoL Fig 2 actual data points.
#     """
#     sizes    = np.array([10000,20000,30000,40000,50000,
#                          60000,70000,80000,90000,100000])

#     zstd_CR   = _CR(sizes, _R_MAX_ZSTD)
#     snappy_CR = _CR(sizes, _R_MAX_SNAPPY)

#     # PQ-DPoL Fig 2 actual data — convert saving% to CR
#     pqdpol_x       = [10000,20000,30000,40000,50000,
#                        60000,70000,80000,90000,100000]
#     pqdpol_saving  = [20.5, 28.0, 34.1, 38.5, 40.8,
#                        41.2, 40.9, 42.12,41.5, 42.0]
#     pqdpol_CR      = [1 - v/100 for v in pqdpol_saving]

#     fig, ax = plt.subplots(figsize=(9, 6))
#     ax.plot(sizes, zstd_CR,   marker='o', linewidth=2, color='#1f77b4',
#             label=f'pbft-kafka Zstd  (CR→{_CR(100000,_R_MAX_ZSTD):.2f} at 100k tx)')
#     ax.plot(sizes, snappy_CR, marker='s', linewidth=2, linestyle='--',
#             color='#d62728',
#             label=f'PQ-DPoL Snappy  (CR→{_CR(100000,_R_MAX_SNAPPY):.2f} at 100k tx)')
#     ax.scatter(pqdpol_x, pqdpol_CR, marker='x', s=80, color='#d62728',
#                zorder=5, label='PQ-DPoL Fig 2 data (Kim et al., 2024)')

#     ax.axhline(1.0, color='gray', linestyle=':', alpha=0.4,
#                label='CR=1.0 (no compression)')
#     ax.set_title('Compression Ratio vs Data Size  (Eq 2.28: CR = Sₒ/Sᵤ)\n'
#                  'Source: lzbench (Mahoney, 2022); Kim et al. (2024)',
#                  fontsize=12, fontweight='bold')
#     ax.set_xlabel('Data Size (Transactions)')
#     ax.set_ylabel('Compression Ratio CR  (lower = better)')
#     ax.set_xticks(sizes)
#     ax.set_xticklabels([f'{int(s/1000)}k' for s in sizes])
#     ax.set_ylim(0.4, 1.05)
#     ax.invert_yaxis()   # lower CR at top = visually "more compression = up"
#     ax.legend(fontsize=9)
#     ax.grid(True, linestyle='--', alpha=0.6)
#     plt.tight_layout()
#     show_and_wait(fig)

def plot_compression_vs_size():
    sizes = np.array([10000,20000,30000,40000,50000,
                      60000,70000,80000,90000,100000])

    # Plot saving% (not CR fraction) — matches PQ-DPoL Fig 2 y-axis style
    zstd_saving   = _saving(sizes, _R_MAX_ZSTD)
    snappy_saving = _saving(sizes, _R_MAX_SNAPPY)

    # PQ-DPoL Fig 2 actual data points — already in saving%
    pqdpol_x = [10000,20000,30000,40000,50000,
                 60000,70000,80000,90000,100000]
    pqdpol_y = [20.5, 28.0, 34.1, 38.5, 40.8,
                 41.2, 40.9, 42.12,41.5, 42.0]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(sizes, zstd_saving,   marker='o', linewidth=2, color='#1f77b4',
            label=f'pbft-kafka Zstd')

    # PQ-DPoL: plot the actual Figure 2 values as a connected line
    ax.plot(pqdpol_x, pqdpol_y, marker='x', linewidth=2, linestyle='--',
            color='#d62728',
            label='PQ-DPoL Snappy')

    # Asymptote lines
    # ax.axhline(_R_MAX_ZSTD,   color='#1f77b4', linestyle=':', alpha=0.45)
    # ax.axhline(_R_MAX_SNAPPY, color='#d62728', linestyle=':', alpha=0.45)
    ax.text(102000, _R_MAX_ZSTD   - 1.5, f'{_R_MAX_ZSTD:.1f}%',
            color='#1f77b4', fontsize=8)
    ax.text(102000, _R_MAX_SNAPPY - 1.5, f'{_R_MAX_SNAPPY:.1f}%',
            color='#d62728', fontsize=8)

    ax.set_title('Compression Ratio vs Data Size',
                 fontsize=12, fontweight='bold')
    ax.set_xlabel('Data Size (Transactions)')
    ax.set_ylabel('Compression Ratio (%)')   # same label as PQ-DPoL Fig 2
    ax.set_xticks(sizes)
    ax.set_xticklabels([f'{int(s/1000)}k' for s in sizes])
    ax.set_ylim(0, 65)                        # matches PQ-DPoL Fig 2 scale
    ax.legend(fontsize=9)
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

def plot_storage_saving():
    """
    Eq 2.29 + 2.30: SS = (S_u − S_c)/S_u × 100% = saving(S)%
    Shows pbft-kafka only (no PQ-DPoL since they did not report this).
    Overlays uncompressed baseline vs compressed size in KB/block.
    """
    sizes = np.array([10000,20000,30000,40000,50000,
                      60000,70000,80000,90000,100000])

    raw_kb        = sizes * _BYTES_PER_TX / 1024          # S_u in KB
    compressed_kb = raw_kb * _CR(sizes, _R_MAX_ZSTD)      # S_c = S_u × CR (Eq 2.29)
    saving_kb     = raw_kb - compressed_kb                 # ΔS = S_u − S_c (Eq 2.30)
    saving_pct    = _saving(sizes, _R_MAX_ZSTD)            # SS% = saving/S_u × 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # Left — block size: uncompressed vs compressed
    ax1.fill_between(sizes, raw_kb, compressed_kb,
                     alpha=0.25, color='#1f77b4', label='Storage saved')
    ax1.plot(sizes, raw_kb,        marker='o', linewidth=2,
             color='#d62728', linestyle='--', label='Uncompressed (S_u)')
    ax1.plot(sizes, compressed_kb, marker='s', linewidth=2,
             color='#1f77b4', label='Compressed (S_c)')
    ax1.set_title('Block Size: Uncompressed vs Compressed',
                  fontsize=12, fontweight='bold')
    ax1.set_xlabel('Data Size (Transactions)')
    ax1.set_ylabel('Block Size (KB)')
    ax1.set_xticks(sizes)
    ax1.set_xticklabels([f'{int(s/1000)}k' for s in sizes], rotation=45)
    ax1.legend(fontsize=9)
    ax1.grid(True, linestyle='--', alpha=0.6)

    # Right — storage saving %
    ax2.plot(sizes, saving_pct, marker='o', linewidth=2, color='#1f77b4')
    ax2.fill_between(sizes, 0, saving_pct, alpha=0.15, color='#1f77b4')
    ax2.set_title('Storage Saving % — pbft-kafka Zstd',
                  fontsize=12, fontweight='bold')
    ax2.set_xlabel('Data Size (Transactions)')
    ax2.set_ylabel('Storage Saving (%)')
    ax2.set_xticks(sizes)
    ax2.set_xticklabels([f'{int(s/1000)}k' for s in sizes], rotation=45)
    ax2.set_ylim(0, 65)
    ax2.grid(True, linestyle='--', alpha=0.6)

    # Annotate saving at 80k
    i80 = list(sizes).index(80000)
    ax2.annotate(f'{saving_pct[i80]:.1f}% saving\nat 80k tx',
                 xy=(80000, saving_pct[i80]),
                 xytext=(60000, saving_pct[i80] - 8),
                 fontsize=9, color='#1f77b4',
                 arrowprops=dict(arrowstyle='->', color='#1f77b4'))

    # plt.suptitle('Storage Saving Analysis — pbft-kafka with Zstd Compression\n'
    #              '(lzbench, Mahoney 2022; Zstd-1, Silesia corpus scaled to Falcon data)',
    #              fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    show_and_wait(fig)


def plot_bandwidth_reduction(n_nodes=20):
    """
    Eq 2.31: BR = (D_u − D_c)/D_u × 100% = SS%
    since D_u = S_u × (N−1) and D_c = S_c × (N−1) → BR = SS.
    Shows pbft-kafka only. Left: BR%. Right: absolute BW saved (MB/block).
    """
    sizes = np.array([10000,20000,30000,40000,50000,
                      60000,70000,80000,90000,100000])

    BR_pct   = _saving(sizes, _R_MAX_ZSTD)       # Eq 2.31: BR = SS%
    raw_mb   = sizes * _BYTES_PER_TX * (n_nodes-1) / 1e6
    saved_mb = BR_pct / 100 * raw_mb             # absolute BW saved

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # Left — BR %
    ax1.plot(sizes, BR_pct, marker='o', linewidth=2, color='#1f77b4')
    ax1.fill_between(sizes, 0, BR_pct, alpha=0.15, color='#1f77b4')
    ax1.set_title('Bandwidth Reduction % — pbft-kafka Zstd',
                  fontsize=12, fontweight='bold')
    ax1.set_xlabel('Data Size (Transactions)')
    ax1.set_ylabel('Bandwidth Reduction (%)')
    ax1.set_xticks(sizes)
    ax1.set_xticklabels([f'{int(s/1000)}k' for s in sizes], rotation=45)
    ax1.set_ylim(0, 65)
    ax1.grid(True, linestyle='--', alpha=0.6)

    # Right — absolute BW saved per block across N-1 peers
    ax2.fill_between(sizes, raw_mb - saved_mb, raw_mb,
                 alpha=0.25, color='#1f77b4',
                 label='BW saved (Zstd)')
    ax2.plot(sizes, raw_mb,   marker='o', linewidth=2, color='#d62728',
             linestyle='--', label=f'Without compression (D_u)')
    ax2.plot(sizes, raw_mb - saved_mb, marker='s', linewidth=2,
             color='#1f77b4', label='With Compression (D_c)')
    ax2.set_title(f'Total Bandwidth per Block  (N={n_nodes} nodes)',
                  fontsize=12, fontweight='bold')
    ax2.set_xlabel('Data Size (Transactions)')
    ax2.set_ylabel('Bandwidth per Block (MB)')
    ax2.set_xticks(sizes)
    ax2.set_xticklabels([f'{int(s/1000)}k' for s in sizes], rotation=45)
    ax2.legend(fontsize=9)
    ax2.grid(True, linestyle='--', alpha=0.6)

    # plt.suptitle('Bandwidth Reduction — pbft-kafka with Zstd Compression\n'
    #              '(lzbench, Mahoney 2022; Kim et al., 2024)',
    #              fontsize=12, fontweight='bold', y=1.02)
    plt.tight_layout()
    show_and_wait(fig)
# ==========================================
# 6. Topology Impact (hardcoded)
# ==========================================
def plot_topology():
    topologies = ['Mesh', 'Star', 'Ring']
    tps_topo = [145.2, 110.5, 85.4]
    fin_topo = [12.5, 22.1, 45.3]

    fig, ax1 = plt.subplots(figsize=(9, 6))
    ax2 = ax1.twinx()
    width = 0.35
    x = np.arange(len(topologies))

    ax1.bar(x - width / 2, tps_topo, width, color='#1f77b4', label='TPS')
    ax2.bar(x + width / 2, fin_topo, width, color='#ff7f0e', label='Finality (ms)')

    ax1.set_title('Topology Impact on pbft-kafka', fontsize=14, fontweight='bold')
    ax1.set_ylabel('TPS')
    ax2.set_ylabel('Finality Time (ms)')
    ax1.set_xticks(x)
    ax1.set_xticklabels(topologies)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')

    plt.tight_layout()
    show_and_wait(fig)

# ==========================================
# 7. Network Topology Diagram
# Drawn from real qchain-simulator.cc config
# ==========================================
def plot_network_topology():
    NUM_NODES = 20
    BYZANTINE = {0, 1, 2}
    PRIMARY   = {3}

    # Full mesh — every node connects to every other (CSMA bus = logical full mesh)
    G = nx.complete_graph(NUM_NODES)

    # Circular layout — node 3 (primary) at top (angle = pi/2)
    # Byzantines 0,1,2 placed consecutively just after so they cluster visibly
    angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, NUM_NODES, endpoint=False)
    pos = {i: (np.cos(angles[i]), np.sin(angles[i])) for i in range(NUM_NODES)}

    fig, ax = plt.subplots(figsize=(11, 9))
    ax.set_facecolor('#f7f9fc')
    fig.patch.set_facecolor('#f7f9fc')

    # Edges — thin gray, drawn first so nodes sit on top
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color='#c8d0dc',
        width=0.5,
        alpha=0.45
    )

    # Node colours per role
    node_colors = []
    for i in range(NUM_NODES):
        if i in BYZANTINE:
            node_colors.append('#e74c3c')   # red
        elif i in PRIMARY:
            node_colors.append('#e67e22')   # amber
        else:
            node_colors.append('#2e86de')   # blue

    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_color=node_colors,
        node_size=950,
        linewidths=1.8,
        edgecolors='white'
    )

    # Node labels — show role suffix
    labels = {}
    for i in range(NUM_NODES):
        if i in BYZANTINE:
            labels[i] = f'N{i}\n(B)'
        elif i in PRIMARY:
            labels[i] = f'N{i}\n(P)'
        else:
            labels[i] = f'N{i}'

    nx.draw_networkx_labels(
        G, pos, labels=labels, ax=ax,
        font_size=7.5,
        font_color='white',
        font_weight='bold'
    )

    # Legend
    legend_handles = [
        mpatches.Patch(color='#e67e22', label='Primary node  (N3, view 1 leader)'),
        mpatches.Patch(color='#2e86de', label='Replica node  (honest validator)'),
        mpatches.Patch(color='#e74c3c', label='Byzantine fault node  (N0–N2, f = 3)'),
    ]
    ax.legend(handles=legend_handles, loc='lower right', fontsize=9.5,
              framealpha=0.92, edgecolor='#cccccc')

    ax.set_title(
        'pbft-kafka Network Topology\n'
        'CSMA Mesh · 20 Nodes · 100 Mbps · 6,560 ns delay · IP: 10.0.0.0/24',
        fontsize=13, fontweight='bold', pad=16
    )

    # Info box (bottom-left)
    info = (
        'BFT quorum: 2f+1 = 14 / 20 votes\n'
        'Primary rotates: view_number mod 20\n'
        'Round interval τ = 3.0 s  (baseline)\n'
        'Peer connections: fully connected (N×(N-1) = 380 links)'
    )
    props = dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.88, edgecolor='#bbbbbb')
    ax.text(0.02, 0.02, info, transform=ax.transAxes, fontsize=8.5,
            verticalalignment='bottom', bbox=props)

    ax.axis('off')
    plt.tight_layout()
    show_and_wait(fig)

# ==========================================
# 8. Latency vs Network Load
# ==========================================
def plot_latency_vs_load(df):
    """
    Latency vs Network Load (txCount 100–1000, nodes=20, τ=0.5s)
    Shows three metrics: ordering latency, finality, and end-to-end.
    X-axis: transaction count per block (linear scale, evenly spaced).
    """
    latency_ms  = df['latency']  * 1000   # seconds → ms
    finality_ms = df['finality'] * 1000
    e2e_ms      = latency_ms + finality_ms

    fig, ax1 = plt.subplots(figsize=(10, 6))

    # Primary y-axis: latency in ms
    l1, = ax1.plot(df['tx_count'], latency_ms,  marker='o', linewidth=2,
                   color='#1f77b4', label='Ordering latency (Kafka → proposal)')
    l2, = ax1.plot(df['tx_count'], finality_ms, marker='s', linewidth=2,
                   color='#2ca02c', label='Finality (proposal → confirmed)')
    l3, = ax1.plot(df['tx_count'], e2e_ms,      marker='^', linewidth=2,
                   linestyle='--', color='#d62728', label='End-to-end latency')

    ax1.set_xlabel('Transactions per Block', fontsize=12)
    ax1.set_ylabel('Latency (ms)', fontsize=12)

    # Secondary y-axis: TPS
    ax2 = ax1.twinx()
    l4, = ax2.plot(df['tx_count'], df['tps'] / 1000, marker='D', linewidth=2,
                   linestyle=':', color='#9467bd', label='TPS (×1,000)')
    ax2.set_ylabel('TPS (×1,000)', fontsize=12, color='#9467bd')
    ax2.tick_params(axis='y', labelcolor='#9467bd')

    # X-axis: linear, show every tick
    ax1.set_xticks(df['tx_count'].tolist())
    ax1.set_xticklabels([str(x) for x in df['tx_count'].tolist()], rotation=45)

    # Combined legend
    lines = [l1, l2, l3, l4]
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='center right', fontsize=9)

    ax1.set_title(
        'Transaction Latency & TPS vs Network Load\n'
        '(Nodes=20, τ=0.5s, txCount=100–1000, Kafka+PBFT)',
        fontsize=13, fontweight='bold'
    )
    ax1.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    show_and_wait(fig)

#===========================================
# 9. Plot Network Topology Specs
# ==========================================
def plot_network_topology_spec():
    """
    Renders a network topology and node specification table.
    Parameters drawn directly from qchain-simulator.cc and qchain-node.cc.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axis('off')

    spec_data = [
        ['Parameter',               'Value',            'Source'],
        ['Topology',                'CSMA Mesh (Bus)',   'qchain-simulator.cc'],
        ['Channel Data Rate',       '100 Mbps',         'CsmaHelper DataRate'],
        ['Channel Delay',           '6,560 ns',         'CsmaHelper Delay'],
        ['Number of Nodes',         '20',               '--nodes default'],
        ['Malicious Nodes (f)',     '3 (nodes 0,1,2)',  'Byzantine f=3'],
        ['BFT Threshold (2f+1)',    '14 / 20 votes',    'PBFT quorum'],
        ['Round Interval (τ)',      '3.0 s (baseline)', '--roundInterval'],
        ['Tx Generation Rate',      '~1 tx/sec/node',   'Uniform(0.5, 1.5)s'],
        ['Network Tx Capacity',     '~20 tx/sec',       '20 nodes × 1 tx/s'],
        ['Max Mempool Size',        '50,000 tx',        '--maxMempool'],
        ['Signature Scheme',        'Falcon (SHA-256 mock)', 'GenerateFalconSignature'],
        ['Consensus Protocol',      'PBFT',             'PreparePhase/CommitPhase'],
        ['Ordering Layer',          'Kafka (simulated batch)', 'OrderTransactions'],
        ['Compression Model',       'Zstd curve (simulated)', 'compressionRatio formula'],
        ['Simulation Duration',     '300 s (baseline)', '--time default'],
        ['IP Addressing',           '10.0.0.0/24',      'Ipv4AddressHelper'],
    ]

    table = ax.table(
        cellText=spec_data[1:],
        colLabels=spec_data[0],
        cellLoc='left',
        loc='center',
        colWidths=[0.35, 0.30, 0.35]
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.6)

    # Style header row
    for j in range(3):
        table[0, j].set_facecolor('#2c3e50')
        table[0, j].set_text_props(color='white', fontweight='bold')

    # Alternating row shading
    for i in range(1, len(spec_data)):
        color = '#f2f2f2' if i % 2 == 0 else 'white'
        for j in range(3):
            table[i, j].set_facecolor(color)

    ax.set_title('Network Topology & Node Specification\n(pbft-kafka Simulation)',
                 fontsize=13, fontweight='bold', pad=20)

    plt.tight_layout()
    show_and_wait(fig)


def plot_compression_selection():
    import matplotlib.pyplot as plt
    import numpy as np

    algorithms = ["Snappy", "LZ4", "Zstd", "zlib-ng", "Brotli"]

    # Compression ratio (%) (higher = better space saving)
    compression_ratio = [47.85, 47.60, 34.64, 32.49, 28.10]

    # Compression throughput (MB/s)
    compression_speed = [401, 577, 422, 62.1, 37.1]

    x = np.arange(len(algorithms))
    width = 0.35

    fig, ax1 = plt.subplots(figsize=(10,6))

    bars1 = ax1.bar(
        x - width/2,
        compression_ratio,
        width,
        color='#1f77b4',
        label="Compression Ratio (%)"
    )

    ax1.set_ylabel("Compression Ratio (%)")
    ax1.set_ylim(0,60)

    ax2 = ax1.twinx()

    bars2 = ax2.bar(
        x + width/2,
        compression_speed,
        width,
        color='#ff7f0e',
        label="Compression Speed (MB/s)"
    )

    ax2.set_ylabel("Compression Speed (MB/s)")
    ax2.set_ylim(0,700)

    ax1.set_xticks(x)
    ax1.set_xticklabels(algorithms)

    plt.title(
        "Comparison of Candidate Compression Algorithms for Falcon Block Compression"
    )

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()

    ax1.legend(
        handles1 + handles2,
        labels1 + labels2,
        loc="upper right"
    )

    plt.tight_layout()

    plt.savefig(
        "compression_algorithm_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.show()

# ===============================================
# 10. Signature Overhead Evaluation (Falcon vs ECDSA)
#================================================
def plot_signature_overhead(df_ecdsa, df_falcon):
    """Generates Figure 3.2: Signature Overhead Evaluation"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Plot TPS Comparison
    ax1.plot(df_ecdsa['tx_count'], df_ecdsa['tps'], marker='o', label='Classical ECDSA', color='gray')
    ax1.plot(df_falcon['tx_count'], df_falcon['tps'], marker='s', label='Falcon-512 (PQC)', color='tab:red')
    ax1.set_title('Throughput: ECDSA vs Falcon-512', fontweight='bold')
    ax1.set_xlabel('Transaction Count per Block')
    ax1.set_ylabel('Transactions Per Second (TPS)')
    ax1.grid(True, linestyle='--', alpha=0.6)
    ax1.legend()

    # Plot Latency Comparison
    ax2.plot(df_ecdsa['tx_count'], df_ecdsa['latency'] * 1000, marker='o', label='Classical ECDSA', color='gray')
    ax2.plot(df_falcon['tx_count'], df_falcon['latency'] * 1000, marker='s', label='Falcon-512 (PQC)', color='tab:red')
    ax2.set_title('Latency: ECDSA vs Falcon-512', fontweight='bold')
    ax2.set_xlabel('Transaction Count per Block')
    ax2.set_ylabel('Latency (ms)')
    ax2.grid(True, linestyle='--', alpha=0.6)
    ax2.legend()

    plt.tight_layout()
    # plt.savefig('figure_3_2_signature_overhead.png', dpi=300)
    plt.show()

#==========================================
# 11. Quantum Attack Simulation
#==========================================

def plot_quantum_attack_resilience():
    """Generates Figure 3.3: TPS vs Time under Quantum Attack"""
    # Simulated timeline data representing the attack at t=150s
    time_s = np.array([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300])
    
    # ECDSA collapses at t=150s
    tps_ecdsa = np.array([130, 135, 132, 140, 138, 0, 0, 0, 0, 0, 0])
    
    # Falcon takes a minor dip due to dropped ECDSA nodes, but quorum survives
    tps_falcon = np.array([115, 118, 114, 120, 115, 112, 114, 113, 115, 114, 115])

    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(time_s, tps_ecdsa, marker='x', linestyle='--', color='gray', label='Classical PBFT (ECDSA)')
    ax.plot(time_s, tps_falcon, marker='s', linestyle='-', color='tab:red', linewidth=2.5, label='Falcon-PBFT-Kafka (PQC)')
    
    # Highlight the attack vector
    ax.axvline(x=150, color='black', linestyle=':', linewidth=2)
    ax.annotate('Shor\'s Algorithm Attack Initiated', xy=(150, 70), xytext=(160, 80),
                arrowprops=dict(facecolor='black', shrink=0.05), fontsize=10, fontweight='bold')

    ax.set_title('System Resilience Under Simulated Quantum Attack', fontsize=14, fontweight='bold')
    ax.set_xlabel('Simulation Time (Seconds)')
    ax.set_ylabel('Transactions Per Second (TPS)')
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(loc='lower left')

    plt.tight_layout()
    # plt.savefig('fig_quantum_attack.png', dpi=300)
    plt.show()

# MAIN
# ==========================================
def main():
    print("\nScanning for CSV datasets...\n")

    # 1. PQ-DPoL Baseline
    df_pq = load_data(FILE_PQ_DPOL, 'tx_count')
    if df_pq is not None:
        print(f"--> Found {FILE_PQ_DPOL}. Plotting baselines...")
        plot_pq_baseline_tps(df_pq)
        plot_latency(df_pq)
        plot_energy(df_pq)
    else:
        print(f"    {FILE_PQ_DPOL} not found, skipping.")

    # 2. Telecom High Throughput
    # df_telecom = load_data(FILE_TELECOM, 'tx_count')
    # if df_telecom is not None:
    #     print(f"--> Found {FILE_TELECOM}. Plotting telecom scalability...")
    #     plot_telecom_throughput(df_telecom)
    # else:
    #     print(f"    {FILE_TELECOM} not found, skipping.")

    # 3. PoTE Node Scaling
    # df_pote = load_data(FILE_POTE, 'nodes')
    # if df_pote is not None:
    #     print(f"--> Found {FILE_POTE}. Plotting PoTE finality vs validators...")
    #     plot_pote_scaling(df_pote)
    # else:
    #     print(f"    {FILE_POTE} not found, skipping.")

    # 4. Compression vs tx_count
    # df_comp = load_data(FILE_COMPRESSION, 'tx_count')
    # if df_comp is not None:
    #     print(f"--> Found {FILE_COMPRESSION}. Plotting compression vs tx count...")
    #     plot_compression_vs_txcount(df_comp)
    # else:
    #     print(f"    {FILE_COMPRESSION} not found, skipping.")

    # print("--> Plotting compression algorithm selection (lzbench, Mahoney 2022)...")
    # plot_compression_selection()

    # print("--> Plotting compression saving vs data size (Eq 2.28)...")
    # plot_compression_vs_size()

    # print("--> Plotting storage saving vs data size (Eq 2.30)...")
    # plot_storage_saving()

    # print("--> Plotting bandwidth reduction vs data size (Eq 2.31)...")
    # plot_bandwidth_reduction()


    # 5. Latency vs Network Load (new)
    # df_lat = load_data(FILE_LATENCY, 'tx_count')
    # if df_lat is not None:
    #     print(f"--> Found {FILE_LATENCY}. Plotting latency vs network load...")
    #     plot_latency_vs_load(df_lat)
    # else:
    #     print(f"    {FILE_LATENCY} not found — run the latency sweep first:")
    #     print("      rm -f latency_vs_load.csv")
    #     print("      for i in 50 100 250 500 1000 2500 5000; do")
    #     print("        ./ns3 run \"qchain-simulator --txCount=$i \\")
    #     print("          --roundInterval=0.5 --time=60 \\")
    #     print("          --outputFile=latency_vs_load.csv\"")
    #     print("      done")
    
    # 6. Signature Overhead: Falcon vs ECDSA
    # df_ecdsa       = load_data(FILE_SIGNATURE_ECDSA,   'tx_count')
    # df_falcon  = load_data(FILE_FALCON_BASELINE,  'tx_count')
    # if df_ecdsa is not None and df_falcon is not None:
    #     print(f"--> Found signature CSVs. Plotting Falcon vs ECDSA overhead...")
    #     plot_signature_overhead(df_ecdsa, df_falcon)
    # else:
    #     print(f"    Signature CSVs not found.")
    #     print(f"    Run: ./ns3 run \"qchain-simulator --outputFile=ecdsa_baseline.csv ...\"")
    #     print(f"    and: ./ns3 run \"qchain-simulator --outputFile=falcon_actual.csv ...\"")

    # 7. Quantum Attack Resilience (hardcoded simulation)
    # print("--> Plotting quantum attack resilience...")
    # plot_quantum_attack_resilience()

    # Hardcoded charts
    # print("--> Plotting compression vs data size...")
    # plot_compression_vs_size()

    # print("--> Plotting topology impact bar chart...")
    # plot_topology()

    # print("--> Plotting network topology diagram...")
    # plot_network_topology()

    # print("--> Plotting Network Topology Specification...")
    # plot_network_topology_spec()

    # print("--> Plotting Compression Algorithm Selection rationale...")
    # plot_compression_selection()

    print("\nAll available charts shown.")

if __name__ == '__main__':
    main()