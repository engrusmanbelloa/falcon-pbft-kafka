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
FILE_BYZ       = 'byz_test.csv'      # f = 6 Byzantine primaries active
FILE_BYZ_CLEAN = 'byz_clean.csv'     # same config, no malicious nodes
FILE_TOPO_MESH = 'topo_mesh.csv'
FILE_TOPO_STAR = 'topo_star.csv'
FILE_TOPO_RING = 'topo_ring.csv'

# columns = ['time', 'tx_count', 'raw_size', 'tps', 'latency', 'finality', 'compression', 'energy', 'nodes']
columns = ['time', 'tx_count', 'height', 'raw_size', 'compressed_size',
           'compression_ratio', 'storage_saving', 'tps', 'latency',
           'finality', 'energy', 'nodes']
# def load_data(filepath, group_by_col):
#     if not os.path.exists(filepath):
#         return None
#     df = pd.read_csv(filepath, names=columns)
#     return df.groupby(group_by_col).mean().reset_index()

def load_data(filepath, group_by_col):
    if not os.path.exists(filepath):
        return None
    df = pd.read_csv(filepath, names=columns)
    ncols = pd.read_csv(filepath, header=None, nrows=1).shape[1]
    if ncols != len(columns):
        print(f"    WARNING: {filepath} has {ncols} columns, expected "
              f"{len(columns)} — stale format, delete and re-run.")
        return None
    return df.groupby(group_by_col).mean().reset_index()

# When OUT_DIR is set (by --out-dir), figures are saved there as PNG files
# named _FIG_NAME instead of being shown interactively.
OUT_DIR   = None
_FIG_NAME = None

def show_and_wait(fig):
    if OUT_DIR:
        name = _FIG_NAME or (fig.axes[0].get_title() or 'figure')
        name = ''.join(c if c.isalnum() or c in '-_.' else '_' for c in name)
        path = os.path.join(OUT_DIR, name + '.png')
        fig.savefig(path, dpi=200, bbox_inches='tight')
        print(f"    saved {path}")
    else:
        plt.show(block=True)
    plt.close(fig)

def rounds_run(sim_time, round_interval, app_start=1.0):
    """
    Number of consensus rounds the simulator actually runs. Apps start at
    app_start and round r starts at app_start + r * round_interval, for
    r = 1, 2, ... while that time is < sim_time. For 600 s and tau = 3 s this
    is 199, not int(600 / 3) = 200.
    """
    return int(np.ceil((sim_time - app_start) / round_interval)) - 1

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
    # The CSV energy column is in Wh (Eq 3.57: 5 uWh per signature + 1 uWh
    # per peer); plot it in microwatt-hours so the axis reads 34-114 uWh
    # instead of 3.4e-05 to 1.14e-04 Wh.
    ax.plot(df['tx_count'], df['energy'] * 1e6, marker='d', color='#9467bd', label='Energy per block')
    ax.set_title('Energy Consumption vs Tx Count (Nodes=20)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Transaction Count')
    ax.set_ylabel(r'Energy ($\mu$Wh)')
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

    ax.set_title('Finality vs Validators (Tx=15, tau=2.0 s)', fontsize=14, fontweight='bold')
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

def measure_bytes_per_tx(filepath):
    """Measured mean serialised transaction length, L_tx (Section 2.3.2.5)."""
    df = pd.read_csv(filepath, names=columns)
    return (df['raw_size'] / df['tx_count']).mean()

def plot_measured_compression(df):
    """
    Measured Zstd compression from simulation (Equations 3.42, 3.61).
    Covers the batch-size range reproducible in NS-3.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # Left — block size: uncompressed vs compressed (measured)
    raw_kb  = df['raw_size'] / 1024
    comp_kb = df['compressed_size'] / 1024

    ax1.fill_between(df['tx_count'], raw_kb, comp_kb,
                     alpha=0.25, color='#1f77b4', label='Storage saved')
    ax1.plot(df['tx_count'], raw_kb, marker='o', linewidth=2,
             color='#d62728', linestyle='--', label='Uncompressed ($S_u$)')
    ax1.plot(df['tx_count'], comp_kb, marker='s', linewidth=2,
             color='#1f77b4', label='Compressed ($S_c$)')
    ax1.set_title('Measured Block Size: Uncompressed vs Zstd',
                  fontsize=12, fontweight='bold')
    ax1.set_xlabel('Transactions per Block')
    ax1.set_ylabel('Block Size (KB)')
    ax1.legend(fontsize=9)
    ax1.grid(True, linestyle='--', alpha=0.6)

    # Right — measured storage saving %
    ax2.plot(df['tx_count'], df['storage_saving'], marker='o',
             linewidth=2, color='#1f77b4')
    ax2.fill_between(df['tx_count'], 0, df['storage_saving'],
                     alpha=0.15, color='#1f77b4')
    ax2.set_title('Measured Storage Saving — Zstd',
                  fontsize=12, fontweight='bold')
    ax2.set_xlabel('Transactions per Block')
    ax2.set_ylabel('Storage Saving (%)')
    ax2.grid(True, linestyle='--', alpha=0.6)

    mean_cr = df['compression_ratio'].mean()
    ax2.annotate(f'Mean CR = {mean_cr:.3f}',
                 xy=(0.55, 0.12), xycoords='axes fraction',
                 fontsize=9, color='#1f77b4')

    plt.tight_layout()
    show_and_wait(fig)

def plot_model_validation(df):
    """
    Validates the saturation model (Eq 2.32) against measured Zstd results
    over the simulated range, before projecting to 10k-100k transactions.
    """
    fig, ax = plt.subplots(figsize=(9, 6))

    # Measured
    ax.scatter(df['tx_count'], df['storage_saving'], marker='o', s=60,
               color='#1f77b4', zorder=5, label='Measured (NS-3, Zstd level 3)')

    # Analytical model over the same range
    x_model = np.linspace(df['tx_count'].min(), df['tx_count'].max(), 200)
    ax.plot(x_model, _saving(x_model, _R_MAX_ZSTD), linewidth=2,
            color='#d62728', linestyle='--',
            label='Saturation model, Eq 2.32')

    ax.set_title('Saturation Model vs Measured Compression',
                 fontsize=12, fontweight='bold')
    ax.set_xlabel('Transactions per Block')
    ax.set_ylabel('Storage Saving (%)')
    ax.legend(fontsize=9)
    ax.grid(True, linestyle='--', alpha=0.6)
    plt.tight_layout()
    show_and_wait(fig)

def plot_compression_vs_size():
    """
    Eq 2.28: CR = S_c / S_u
    Shows compression ratio (fraction remaining) vs data size.
    Lower = better. Overlays PQ-DPoL Fig 2 actual data points.
    """
    sizes    = np.array([10000,20000,30000,40000,50000,
                         60000,70000,80000,90000,100000])

    zstd_CR   = _CR(sizes, _R_MAX_ZSTD)
    snappy_CR = _CR(sizes, _R_MAX_SNAPPY)

    # PQ-DPoL Fig 2 actual data — convert saving% to CR
    pqdpol_x       = [10000,20000,30000,40000,50000,
                       60000,70000,80000,90000,100000]
    pqdpol_saving  = [20.5, 28.0, 34.1, 38.5, 40.8,
                       41.2, 40.9, 42.12,41.5, 42.0]
    pqdpol_CR      = [1 - v/100 for v in pqdpol_saving]

    fig, ax = plt.subplots(figsize=(9, 6))
    ax.plot(sizes, zstd_CR,   marker='o', linewidth=2, color='#1f77b4',
            label=f'pbft-kafka Zstd  (CR→{_CR(100000,_R_MAX_ZSTD):.2f} at 100k tx)')
    ax.plot(sizes, snappy_CR, marker='s', linewidth=2, linestyle='--',
            color='#d62728',
            label=f'PQ-DPoL Snappy  (CR→{_CR(100000,_R_MAX_SNAPPY):.2f} at 100k tx)')
    ax.scatter(pqdpol_x, pqdpol_CR, marker='x', s=80, color='#d62728',
               zorder=5, label='PQ-DPoL Fig 2 data (Kim et al., 2024)')

    ax.axhline(1.0, color='gray', linestyle=':', alpha=0.4,
               label='CR=1.0 (no compression)')
    # ax.set_title('Compression Ratio vs Data Size  (Eq 2.28: CR = Sₒ/Sᵤ)\n'
    #              'Source: lzbench (Mahoney, 2022); Kim et al. (2024)',
    #              fontsize=12, fontweight='bold')
    ax.set_title('Compression Ratio vs Data Size (Projected, Eq 2.32)',
             fontsize=12, fontweight='bold')
    ax.set_xlabel('Data Size (Transactions)')
    ax.set_ylabel('Compression Ratio CR  (lower = better)')
    ax.set_xticks(sizes)
    ax.set_xticklabels([f'{int(s/1000)}k' for s in sizes])
    ax.set_ylim(0.4, 1.05)
    ax.invert_yaxis()   # lower CR at top = visually "more compression = up"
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
# def plot_topology():
#     topologies = ['Mesh', 'Star', 'Ring']
#     tps_topo = [145.2, 110.5, 85.4]
#     fin_topo = [12.5, 22.1, 45.3]

#     fig, ax1 = plt.subplots(figsize=(9, 6))
#     ax2 = ax1.twinx()
#     width = 0.35
#     x = np.arange(len(topologies))

#     ax1.bar(x - width / 2, tps_topo, width, color='#1f77b4', label='TPS')
#     ax2.bar(x + width / 2, fin_topo, width, color='#ff7f0e', label='Finality (ms)')

#     ax1.set_title('Topology Impact on pbft-kafka', fontsize=14, fontweight='bold')
#     ax1.set_ylabel('TPS')
#     ax2.set_ylabel('Finality Time (ms)')
#     ax1.set_xticks(x)
#     ax1.set_xticklabels(topologies)

#     lines1, labels1 = ax1.get_legend_handles_labels()
#     lines2, labels2 = ax2.get_legend_handles_labels()
#     ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')

#     plt.tight_layout()
#     show_and_wait(fig)

# ==========================================
# 7. Network Topology Diagram
# Drawn from real qchain-simulator.cc config
# ==========================================
# def plot_network_topology():
#     NUM_NODES = 20
#     BYZANTINE = {0,1,2,3,4,5}
#     PRIMARY   = {6}

#     # Full mesh — every node connects to every other (CSMA bus = logical full mesh)
#     G = nx.complete_graph(NUM_NODES)

#     # Circular layout — node 3 (primary) at top (angle = pi/2)
#     # Byzantines 0,1,2 placed consecutively just after so they cluster visibly
#     angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, NUM_NODES, endpoint=False)
#     pos = {i: (np.cos(angles[i]), np.sin(angles[i])) for i in range(NUM_NODES)}

#     fig, ax = plt.subplots(figsize=(11, 9))
#     ax.set_facecolor('#f7f9fc')
#     fig.patch.set_facecolor('#f7f9fc')

#     # Edges — thin gray, drawn first so nodes sit on top
#     nx.draw_networkx_edges(
#         G, pos, ax=ax,
#         edge_color='#c8d0dc',
#         width=0.5,
#         alpha=0.45
#     )

#     # Node colours per role
#     node_colors = []
#     for i in range(NUM_NODES):
#         if i in BYZANTINE:
#             node_colors.append('#e74c3c')   # red
#         elif i in PRIMARY:
#             node_colors.append('#e67e22')   # amber
#         else:
#             node_colors.append('#2e86de')   # blue

#     nx.draw_networkx_nodes(
#         G, pos, ax=ax,
#         node_color=node_colors,
#         node_size=950,
#         linewidths=1.8,
#         edgecolors='white'
#     )

#     # Node labels — show role suffix
#     labels = {}
#     for i in range(NUM_NODES):
#         if i in BYZANTINE:
#             labels[i] = f'N{i}\n(B)'
#         elif i in PRIMARY:
#             labels[i] = f'N{i}\n(P)'
#         else:
#             labels[i] = f'N{i}'

#     nx.draw_networkx_labels(
#         G, pos, labels=labels, ax=ax,
#         font_size=7.5,
#         font_color='white',
#         font_weight='bold'
#     )

#     # Legend
#     legend_handles = [
#         mpatches.Patch(color='#e67e22', label='Primary node  (N6, view 1 leader)'),
#         mpatches.Patch(color='#2e86de', label='Replica node  (honest validator)'),
#         mpatches.Patch(color='#e74c3c', label='Byzantine fault node  (N0–N5, f = 6)'),
#     ]
#     ax.legend(handles=legend_handles, loc='lower right', fontsize=9.5,
#               framealpha=0.92, edgecolor='#cccccc')

#     ax.set_title(
#         'pbft-kafka Network Topology\n'
#         'CSMA Mesh · 20 Nodes · 100 Mbps · 6,560 ns delay · IP: 10.0.0.0/24',
#         fontsize=13, fontweight='bold', pad=16
#     )

#     # Info box (bottom-left)
#     info = (
#         'BFT quorum: ⌊2n/3⌋+1 = 14 / 20 votes\n'
#         'Primary rotates: view_number mod 20\n'
#         'Round interval τ = 3.0 s  (baseline)\n'
#         'Peer connections: fully connected (N×(N-1) = 380 links)'
#     )
#     props = dict(boxstyle='round,pad=0.5', facecolor='white', alpha=0.88, edgecolor='#bbbbbb')
#     ax.text(0.02, 0.02, info, transform=ax.transAxes, fontsize=8.5,
#             verticalalignment='bottom', bbox=props)

#     ax.axis('off')
#     plt.tight_layout()
#     show_and_wait(fig)

def plot_topology(csv_map=None):
    """
    Measured topology comparison (Section 2.3.1.1(ix)).

    Mesh  — CSMA, single hop, 6.56 us propagation delay
    Star  — point-to-point hub-and-spoke, 2 hops, 2 ms per hop
    Ring  — point-to-point circular, ~n/4 hops mean, 2 ms per hop

    Skips any topology whose CSV is absent rather than substituting values.
    """
    if csv_map is None:
        csv_map = {'Mesh': FILE_TOPO_MESH,
                   'Star': FILE_TOPO_STAR,
                   'Ring': FILE_TOPO_RING}

    names, tps_topo, fin_topo, blocks = [], [], [], []
    paths = []

    for name, path in csv_map.items():
        if not os.path.exists(path):
            print(f"    {path} not found — '{name}' omitted.")
            continue
        d = pd.read_csv(path, names=columns)
        if d.empty:
            print(f"    {path} is empty — '{name}' committed no blocks.")
            continue
        names.append(name)
        paths.append(path)
        tps_topo.append(d['tps'].mean())
        fin_topo.append(d['finality'].mean() * 1000)   # s -> ms
        blocks.append(len(d))

    if not names:
        print("    No topology CSVs available — topology comparison skipped.")
        return

    fig, ax1 = plt.subplots(figsize=(9, 6))
    ax2 = ax1.twinx()
    width = 0.35
    x = np.arange(len(names))

    b1 = ax1.bar(x - width/2, tps_topo, width, color='#1f77b4', label='TPS')
    b2 = ax2.bar(x + width/2, fin_topo, width, color='#ff7f0e',
                 label='Finality (ms)')

    for b, v in zip(b1, tps_topo):
        ax1.text(b.get_x() + b.get_width()/2, v, f'{v:.0f}',
                 ha='center', va='bottom', fontsize=9)
    for b, v in zip(b2, fin_topo):
        ax2.text(b.get_x() + b.get_width()/2, v, f'{v:.1f}',
                 ha='center', va='bottom', fontsize=9)

    ax1.set_title('Measured Impact of Network Topology on Falcon-PBFT-Kafka',
                  fontsize=13, fontweight='bold')
    ax1.set_ylabel('TPS')
    ax2.set_ylabel('Finality Time (ms)')
    ax1.set_xticks(x)
    ax1.set_xticklabels(names)
    ax1.grid(True, axis='y', linestyle='--', alpha=0.5)
    
    l1, lab1 = ax1.get_legend_handles_labels()
    l2, lab2 = ax2.get_legend_handles_labels()
    ax1.legend(l1 + l2, lab1 + lab2, loc='upper left', framealpha=0.9)
    plt.tight_layout()
    show_and_wait(fig)

    # print("    topology | mean TPS | mean finality (ms) | blocks")
    # for n, t, f, b in zip(names, tps_topo, fin_topo, blocks):
    #     print(f"    {n:<8} | {t:8.1f} | {f:18.2f} | {b:6d}")
    print("    topology | mean TPS | finality (ms) | blocks | eff. tx/s")
    for n, t, f, b, path in zip(names, tps_topo, fin_topo, blocks, paths):
        d = pd.read_csv(path, names=columns)
        nb   = d['height'].nunique()
        span = d['time'].max() - d['time'].min()
        eff  = nb * d['tx_count'].mean() / span if span > 0 else 0
        print(f"    {n:<8} | {t:8.1f} | {f:13.2f} | {nb:6d} | {eff:9.2f}")
        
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
# 9. Plot Network Topology table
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
        ['Malicious Nodes (f)',     '6 (nodes 0-5)',     'Byzantine f=(n-1)/3'],
        ['BFT Threshold [2|V|/3]+1',    '14 / 20 votes',    'PBFT quorum'],
        ['Round Interval (τ)',      '3.0 s (baseline)', '--roundInterval'],
        ['Tx Generation Rate',      '~5 tx/sec/node',   'Uniform(0.1, 0.3)s'],
        ['Network Tx Capacity',     '~100 tx/sec',       '20 nodes × 5 tx/s'],
        ['Max Mempool Size',        '50,000 tx',        '--maxMempool'],
        ['Signature Scheme',        'Falcon surrogate', 'GenerateFalconSignature'],
        ['Consensus Protocol',      'PBFT',             'PreparePhase/CommitPhase'],
        ['Ordering Layer',          'Kafka (simulated batch)', 'OrderTransactions'],
        ['Compression Model',       'Zstd (libzstd, level 3)', 'CompressBlock'],
        ['Mempool retention',       'clearMempool = false',  '--clearMempool'],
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
    show_and_wait(fig)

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
    show_and_wait(fig)

#==========================================
# 11. Quantum Attack Simulation
#==========================================

# def plot_quantum_attack_resilience():
#     """Generates Figure 3.3: TPS vs Time under Quantum Attack"""
#     # Simulated timeline data representing the attack at t=150s
#     time_s = np.array([0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300])
    
#     # ECDSA collapses at t=150s
#     tps_ecdsa = np.array([130, 135, 132, 140, 138, 0, 0, 0, 0, 0, 0])
    
#     # Falcon takes a minor dip due to dropped ECDSA nodes, but quorum survives
#     tps_falcon = np.array([115, 118, 114, 120, 115, 112, 114, 113, 115, 114, 115])

#     fig, ax = plt.subplots(figsize=(10, 6))
    
#     ax.plot(time_s, tps_ecdsa, marker='x', linestyle='--', color='gray', label='Classical PBFT (ECDSA)')
#     ax.plot(time_s, tps_falcon, marker='s', linestyle='-', color='tab:red', linewidth=2.5, label='Falcon-PBFT-Kafka (PQC)')
    
#     # Highlight the attack vector
#     ax.axvline(x=150, color='black', linestyle=':', linewidth=2)
#     ax.annotate('Shor\'s Algorithm Attack Initiated', xy=(150, 70), xytext=(160, 80),
#                 arrowprops=dict(facecolor='black', shrink=0.05), fontsize=10, fontweight='bold')

#     ax.set_title('System Resilience Under Simulated Quantum Attack', fontsize=14, fontweight='bold')
#     ax.set_xlabel('Simulation Time (Seconds)')
#     ax.set_ylabel('Transactions Per Second (TPS)')
#     ax.grid(True, linestyle='--', alpha=0.6)
#     ax.legend(loc='lower left')

#     plt.tight_layout()
#     # plt.savefig('fig_quantum_attack.png', dpi=300)
#     plt.show()

def plot_quantum_attack_resilience(falcon_csv='qa_falcon.csv',
                                   ecdsa_csv='qa_ecdsa.csv',
                                   attack_t=150):
    cols = ['time', 'tps', 'scheme', 'attack_active']
    if not (os.path.exists(falcon_csv) and os.path.exists(ecdsa_csv)):
        print("Attack CSVs not found — run the two simulations first.")
        return

    df_f = pd.read_csv(falcon_csv, names=cols)
    df_e = pd.read_csv(ecdsa_csv,  names=cols)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(df_e['time'], df_e['tps'], marker='x', linestyle='--',
            color='gray', label='Classical PBFT (ECDSA)')
    ax.plot(df_f['time'], df_f['tps'], marker='s', linestyle='-',
            color='tab:red', linewidth=2.5, label='Falcon-PBFT-Kafka (PQC)')

    ax.axvline(x=attack_t, color='black', linestyle=':', linewidth=2)
    ymax = max(df_e['tps'].max(), df_f['tps'].max())
    ax.annotate("Shor's Algorithm Attack Initiated",
                xy=(attack_t, ymax * 0.55), xytext=(attack_t + 12, ymax * 0.65),
                arrowprops=dict(facecolor='black', shrink=0.05),
                fontsize=10, fontweight='bold')

    ax.set_title('System Resilience Under Simulated Quantum Attack',
                 fontsize=14, fontweight='bold')
    ax.set_xlabel('Simulation Time (Seconds)')
    ax.set_ylabel('Transactions Per Second (TPS)')
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(loc='lower left')
    plt.tight_layout()
    show_and_wait(fig)

def plot_byzantine_resilience(byz_csv=FILE_BYZ, clean_csv=FILE_BYZ_CLEAN,
                              round_interval=3.0, sim_time=600.0, app_start=1.0):
    """
    Byzantine fault tolerance under f = 6 malicious primaries acting with
    probability 0.15 per proposal (Section 2.3.1.1(ii)).

    Left  — committed block height over time: gaps mark rounds where a
            Byzantine primary's invalid proposal failed Equation (3.6)
            and no quorum formed.
    Right — round success ratio, Byzantine vs fault-free.
    """
    # byz_csv / clean_csv may be one file or a list of per-seed files. The
    # left panel shows the first file; the right panel the mean (+/- sd).
    byz_list   = [byz_csv] if isinstance(byz_csv, str) else list(byz_csv)
    clean_list = [clean_csv] if isinstance(clean_csv, str) else list(clean_csv)
    if not byz_list:
        print("    no Byzantine CSVs given — Byzantine plot skipped.")
        return
    byz_csv    = byz_list[0]
    if not os.path.exists(byz_csv):
        print(f"    {byz_csv} not found — Byzantine plot skipped.")
        return

    df_b = pd.read_csv(byz_csv, names=columns)
    if 'height' not in df_b.columns or df_b['height'].isna().all():
        print(f"    {byz_csv} has no height column — re-run after rebuilding.")
        return
    
    df_b = pd.read_csv(byz_csv, names=columns)
    # One row per node per block: collapse to one row per committed block
    blocks_b = df_b.groupby('height')['time'].min().reset_index()

    
    # Denominator = rounds actually run (199 for 600 s, tau = 3 s), not
    # int(sim_time / round_interval) = 200.
    rounds_expected  = rounds_run(sim_time, round_interval, app_start)
    rounds_committed = len(blocks_b)

    def _ratios(files):
        return [pd.read_csv(f, names=columns)['height'].nunique()
                / rounds_expected * 100 for f in files if os.path.exists(f)]
    r_b = _ratios(byz_list)
    ratio_b = float(np.mean(r_b))
    sd_b    = float(np.std(r_b, ddof=1)) if len(r_b) > 1 else 0.0

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6))

    # --- Left: block height vs time ---
    ax1.step(blocks_b['time'], blocks_b['height'], where='post',
             linewidth=2, color='#1f77b4', label='Committed height')

    # Ideal progression: one block per scheduled round
    ideal_t = app_start + round_interval * np.arange(1, rounds_expected + 1)
    ax1.plot(ideal_t, np.arange(1, len(ideal_t) + 1), linestyle='--',
             linewidth=1.5, color='gray', label='Fault-free (1 block/round)')

    # Mark the rounds lost to Byzantine proposals
    heights = blocks_b['height'].values
    times   = blocks_b['time'].values
    for i in range(1, len(heights)):
        if times[i] - times[i-1] > round_interval * 1.5:
            ax1.axvspan(times[i-1], times[i], alpha=0.12, color='#d62728')

    ax1.set_title('Ledger Progression Under Byzantine Primaries',
                  fontsize=12, fontweight='bold')
    ax1.set_xlabel('Simulation Time (s)')
    ax1.set_ylabel('Committed Block Height')
    ax1.legend(fontsize=9)
    ax1.grid(True, linestyle='--', alpha=0.6)

    # --- Right: round success ratio ---
    labels = ['Byzantine\n(f = 6, p = 0.15)']
    ratios = [ratio_b]
    sds    = [sd_b]
    colors = ['#d62728']

    r_c = _ratios(clean_list)
    if r_c:
        labels.insert(0, 'Fault-free\n(f = 0)')
        ratios.insert(0, float(np.mean(r_c)))
        sds.insert(0, float(np.std(r_c, ddof=1)) if len(r_c) > 1 else 0.0)
        colors.insert(0, '#2ca02c')
    else:
        print(f"    {clean_csv} not found — fault-free comparison omitted.")

    n_seeds = len(r_b)
    bars = ax2.bar(labels, ratios, color=colors, width=0.5,
                   yerr=sds if n_seeds > 1 else None, capsize=6)
    for b, v, e in zip(bars, ratios, sds):
        txt = f'{v:.1f}%' if n_seeds == 1 else f'{v:.1f} ± {e:.1f}%'
        ax2.text(b.get_x() + b.get_width()/2, v + e + 1.5, txt,
                 ha='center', fontsize=11, fontweight='bold')

    ax2.set_title('Round Success Ratio', fontsize=12, fontweight='bold')
    ax2.set_ylabel(f'Rounds Committing a Block (% of {rounds_expected} rounds run)')
    ax2.set_ylim(0, 110)
    ax2.axhline(100, color='gray', linestyle=':', alpha=0.5)
    ax2.grid(True, axis='y', linestyle='--', alpha=0.6)

    plt.tight_layout()
    show_and_wait(fig)

    print(f"    Byzantine (first file): {rounds_committed}/{rounds_expected} rounds "
          f"committed; mean over {n_seeds} file(s): {ratio_b:.1f}% +/- {sd_b:.1f}")
    
# MAIN
# ==========================================
# def main():
#     print("\nScanning for CSV datasets...\n")

#     # 1. PQ-DPoL Baseline
#     df_pq = load_data(FILE_PQ_DPOL, 'tx_count')
#     if df_pq is not None:
#         print(f"--> Found {FILE_PQ_DPOL}. Plotting baselines...")
#         plot_pq_baseline_tps(df_pq)
#         plot_latency(df_pq)
#         plot_energy(df_pq)
#     else:
#         print(f"    {FILE_PQ_DPOL} not found, skipping.")

#     # 2. Telecom High Throughput
#     # df_telecom = load_data(FILE_TELECOM, 'tx_count')
#     # if df_telecom is not None:
#     #     print(f"--> Found {FILE_TELECOM}. Plotting telecom scalability...")
#     #     plot_telecom_throughput(df_telecom)
#     # else:
#     #     print(f"    {FILE_TELECOM} not found, skipping.")

#     # 3. PoTE Node Scaling
#     # df_pote = load_data(FILE_POTE, 'nodes')
#     # if df_pote is not None:
#     #     print(f"--> Found {FILE_POTE}. Plotting PoTE finality vs validators...")
#     #     plot_pote_scaling(df_pote)
#     # else:
#     #     print(f"    {FILE_POTE} not found, skipping.")

#     # # 4. Compression vs tx_count
#     # # df_comp = load_data(FILE_COMPRESSION, 'tx_count')
#     # # if df_comp is not None:
#     # #     print(f"--> Found {FILE_COMPRESSION}. Plotting compression vs tx count...")
#     # #     plot_compression_vs_txcount(df_comp)
#     # # else:
#     # #     print(f"    {FILE_COMPRESSION} not found, skipping.")

#     # print("--> Plotting compression algorithm selection (lzbench, Mahoney 2022)...")
#     # plot_compression_selection()

#     # print("--> Plotting compression saving vs data size (Eq 2.28)...")
#     # plot_compression_vs_size()

#     # print("--> Plotting storage saving vs data size (Eq 2.30)...")
#     # plot_storage_saving()

#     # print("--> Plotting bandwidth reduction vs data size (Eq 2.31)...")
#     # plot_bandwidth_reduction()

#     # 4. Compression — measured (simulated range)
#     df_comp = load_data(FILE_PQ_DPOL, 'tx_count')
#     if df_comp is not None:
#         global _BYTES_PER_TX
#         _BYTES_PER_TX = measure_bytes_per_tx(FILE_PQ_DPOL)
#         print(f"--> Measured mean serialised tx length: {_BYTES_PER_TX:.1f} bytes")

#         print("--> Plotting measured Zstd compression...")
#         plot_measured_compression(df_comp)

#         print("--> Validating saturation model against measurement...")
#         plot_model_validation(df_comp)
#     else:
#         print("    No CSV found — measured compression skipped.")

#     # 5. Compression — projected (beyond simulated range)
#     print("--> Plotting projected compression (Eq 2.32)...")
#     plot_compression_vs_size()
#     plot_storage_saving()
#     plot_bandwidth_reduction()


#     # 5. Latency vs Network Load (new)
#     # df_lat = load_data(FILE_LATENCY, 'tx_count')
#     # if df_lat is not None:
#     #     print(f"--> Found {FILE_LATENCY}. Plotting latency vs network load...")
#     #     plot_latency_vs_load(df_lat)
#     # else:
#     #     print(f"    {FILE_LATENCY} not found — run the latency sweep first:")
#     #     print("      rm -f latency_vs_load.csv")
#     #     print("      for i in 50 100 250 500 1000 2500 5000; do")
#     #     print("        ./ns3 run \"qchain-simulator --txCount=$i \\")
#     #     print("          --roundInterval=0.5 --time=60 \\")
#     #     print("          --outputFile=latency_vs_load.csv\"")
#     #     print("      done")
    
#     # 6. Signature Overhead: Falcon vs ECDSA
#     # df_ecdsa       = load_data(FILE_SIGNATURE_ECDSA,   'tx_count')
#     # df_falcon  = load_data(FILE_FALCON_BASELINE,  'tx_count')
#     # if df_ecdsa is not None and df_falcon is not None:
#     #     print(f"--> Found signature CSVs. Plotting Falcon vs ECDSA overhead...")
#     #     plot_signature_overhead(df_ecdsa, df_falcon)
#     # else:
#     #     print(f"    Signature CSVs not found.")
#     #     print(f"    Run: ./ns3 run \"qchain-simulator --outputFile=ecdsa_baseline.csv ...\"")
#     #     print(f"    and: ./ns3 run \"qchain-simulator --outputFile=falcon_actual.csv ...\"")

#     # 7. Quantum Attack Resilience (hardcoded simulation)
#     print("--> Plotting quantum attack resilience...")
#     plot_quantum_attack_resilience()

    

#     # Hardcoded charts
#     # print("--> Plotting compression vs data size...")
#     # plot_compression_vs_size()

#     # print("--> Plotting topology impact bar chart...")
#     # plot_topology()

#     # print("--> Plotting network topology diagram...")
#     # plot_network_topology()

#     # print("--> Plotting Network Topology Specification...")
#     # plot_network_topology_spec()

#     # print("--> Plotting Compression Algorithm Selection rationale...")
#     # plot_compression_selection()

#     print("\nAll available charts shown.")

def main():
    print("\nScanning for CSV datasets...\n")

    # --- 1. Baseline TPS, latency, energy (Section 2.4) ---
    # df_pq = load_data(FILE_PQ_DPOL, 'tx_count')
    # if df_pq is not None:
    #     print(f"--> {FILE_PQ_DPOL}: baseline charts")
    #     plot_pq_baseline_tps(df_pq)
    #     plot_latency(df_pq)
    #     plot_energy(df_pq)
    # else:
    #     print(f"    {FILE_PQ_DPOL} not found, skipping baselines.")

    # --- 2. Telecom high-throughput sweep ---
    # df_telecom = load_data(FILE_TELECOM, 'tx_count')
    # if df_telecom is not None:
    #     print(f"--> {FILE_TELECOM}: telecom scalability")
    #     plot_telecom_throughput(df_telecom)
    # else:
        # print(f"    {FILE_TELECOM} not found, skipping.")

    # --- 3. PoTE finality scaling ---
    df_pote = load_data(FILE_POTE, 'nodes')
    if df_pote is not None:
        print(f"--> {FILE_POTE}: finality vs validator count")
        plot_pote_scaling(df_pote)
    else:
        print(f"    {FILE_POTE} not found, skipping.")

    # --- 4. Compression: algorithm selection (Section 2.3.1) ---
    # print("--> Compression algorithm selection (lzbench, Mahoney 2022)")
    # plot_compression_selection()

    # --- 5. Compression: MEASURED over the simulated range ---
    # if df_pq is not None:
    #     global _BYTES_PER_TX
    #     _BYTES_PER_TX = measure_bytes_per_tx(FILE_PQ_DPOL)
    #     print(f"--> Measured mean serialised tx length L_tx = {_BYTES_PER_TX:.1f} bytes")
    #     print("--> Measured Zstd compression")
    #     plot_measured_compression(df_pq)
    #     print("--> Saturation model vs measurement")
    #     plot_model_validation(df_pq)
    # else:
    #     print("    No CSV — measured compression skipped.")

    # --- 6. Compression: PROJECTED beyond the simulated range ---
    # print("--> Projected compression (Eq 2.32)")
    # plot_compression_vs_size()
    # plot_storage_saving()
    # plot_bandwidth_reduction()

    # --- 7. Latency vs network load ---
    # df_lat = load_data(FILE_LATENCY, 'tx_count')
    # if df_lat is not None:
    #     print(f"--> {FILE_LATENCY}: latency vs load")
    #     plot_latency_vs_load(df_lat)
    # else:
    #     print(f"    {FILE_LATENCY} not found — run the latency sweep:")
    #     print("      for i in 50 100 250 500 1000; do")
    #     print("        ./ns3 run \"qchain-simulator --txCount=$i \\")
    #     print("          --roundInterval=0.5 --time=60 \\")
    #     print("          --outputFile=latency_vs_load.csv\"; done")

    # --- 8. Signature overhead: Falcon vs ECDSA (Section 3.4.1) ---
    # df_ecdsa  = load_data(FILE_SIGNATURE_ECDSA, 'tx_count')
    # df_falcon = load_data(FILE_FALCON_BASELINE, 'tx_count')
    # if df_ecdsa is not None and df_falcon is not None:
    #     print("--> Signature overhead: Falcon vs ECDSA")
    #     plot_signature_overhead(df_ecdsa, df_falcon)
    # else:
        # print("    Signature CSVs not found — run both:")
        # print("      ./ns3 run \"qchain-simulator --UseFalcon=false "
        #       "--outputFile=ecdsa_baseline.csv ...\"")
        # print("      ./ns3 run \"qchain-simulator --UseFalcon=true  "
        #       "--outputFile=falcon_actual.csv ...\"")

    # --- 9. Quantum attack resilience (Section 3.4.2) ---
    # print("--> Quantum attack resilience")
    # plot_quantum_attack_resilience()

    # --- 9b. Byzantine fault tolerance (Section 2.4 / Comment 11) ---
    print("--> Byzantine fault tolerance")
    plot_byzantine_resilience()

    # --- 10. Topology and configuration ---
    # print("--> Topology impact")
    # plot_topology()
    # print("--> Network topology diagram")
    # plot_network_topology()
    # print("--> Configuration table")
    # plot_network_topology_spec()
    

    print("\nAll available charts shown.")

def regenerate_all(data_dir, out_dir):
    """
    Draw every Chapter 4 figure from re-run data into out_dir (never shown,
    never overwriting the originals). data_dir is thesis-results/pooled as
    written by scratch/qchain/analyze_thesis.py: seeds are pooled into one CSV
    per experiment (figures show the mean over seeds; the tables in
    THESIS_NUMBERS.md give mean +/- sd), and the Byzantine figure takes the
    per-seed files.
    """
    global OUT_DIR, _FIG_NAME
    out_dir = os.path.abspath(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    OUT_DIR = out_dir
    os.chdir(data_dir)
    import glob

    def fig(name, fn, *a, **k):
        global _FIG_NAME
        _FIG_NAME = name
        fn(*a, **k)

    fig('fig_4_1_topology', plot_topology)
    df_pq = load_data(FILE_PQ_DPOL, 'tx_count')
    fig('fig_4_2_tps_vs_pqdpol', plot_pq_baseline_tps, df_pq)
    fig('fig_4_3_latency', plot_latency, df_pq)
    fig('fig_4_4_energy', plot_energy, df_pq)
    fig('fig_4_5_finality_vs_validators', plot_pote_scaling, load_data(FILE_POTE, 'nodes'))
    fig('fig_4_6_signature_overhead', plot_signature_overhead,
        load_data(FILE_SIGNATURE_ECDSA, 'tx_count'), load_data(FILE_FALCON_BASELINE, 'tx_count'))
    fig('fig_4_7_compression_projected', plot_compression_vs_size)
    fig('fig_4_8_storage_projected', plot_storage_saving)
    fig('fig_4_9_bandwidth_projected', plot_bandwidth_reduction)
    fig('fig_4_10_byzantine', plot_byzantine_resilience,
        sorted(glob.glob('byz/tamper_off_s*.csv'), key=lambda p: int(p.split('_s')[-1][:-4])),
        sorted(glob.glob('byz/clean_s*.csv'), key=lambda p: int(p.split('_s')[-1][:-4])))
    fig('fig_4_11_quantum_attack', plot_quantum_attack_resilience)
    df_lat = load_data(FILE_LATENCY, 'tx_count')
    if df_lat is not None and len(df_lat):
        fig('fig_latency_vs_load', plot_latency_vs_load, df_lat)
    _FIG_NAME = None

if __name__ == '__main__':
    import sys
    if '--data-dir' in sys.argv:
        a = sys.argv
        regenerate_all(a[a.index('--data-dir') + 1],
                       a[a.index('--out-dir') + 1] if '--out-dir' in a else 'figures_new')
        sys.exit(0)
    main()