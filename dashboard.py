#!/usr/bin/env python3
"""
dashboard.py  –  Falcon-PBFT-Kafka Real-Time Benchmark Dashboard

Launches the NS-3 binary as a subprocess, sweeps txPerRound 3->19,
watches the output CSVs as they are written, and updates all charts live.

Requirements:
    pip install matplotlib networkx

Usage:
    python dashboard.py
    python dashboard.py --ns3bin=./ns3 --topology=mesh
"""

import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import networkx as nx
import math
import subprocess
import threading
import time
import os
import csv
import argparse
from collections import deque
from datetime import datetime

# ── Parse CLI args before Tk starts ──────────────────────────────────────────
parser = argparse.ArgumentParser(add_help=False)
parser.add_argument('--ns3bin',   default='./ns3')
parser.add_argument('--topology', default='mesh')
parser.add_argument('--nodes',    default='10')
parser.add_argument('--simtime',  default='200')
ARGS, _ = parser.parse_known_args()

# ── Colour palette ────────────────────────────────────────────────────────────
C = {
    "bg":     "#f5f7fa",
    "panel":  "#ffffff",
    "dark":   "#2c3e50",
    "med":    "#34495e",
    "light":  "#7f8c8d",
    "border": "#bdc3c7",
    "grid":   "#ecf0f1",
    "pbft":   "#2980b9",
    "dpol":   "#e74c3c",
    "comp":   "#27ae60",
    "energy": "#e67e22",
    "gold":   "#f1c40f",
    "bad":    "#e74c3c",
    "mesh":   "#8e44ad",
    "star":   "#16a085",
    "ring":   "#d35400",
}

UPDATE_MS = 1200   # chart refresh interval

# ── Base-paper constants ──────────────────────────────────────────────────────
DPOL_TX  = list(range(3, 20))
DPOL_TPS = [62.86, 73.94, 84.18, 89.09, 94.04,
            106.12, 110.91, 111.11, 115.56, 126.06,
            123.43, 125.86, 139.39, 133.88, 135.66,
            136.36, 136.26]

# ── CSV reader (live — file may be partially written) ────────────────────────
def read_csv_live(path):
    rows = []
    if not os.path.isfile(path):
        return rows
    try:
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
    except Exception:
        pass
    rows.sort(key=lambda r: r[0])
    return rows

def unzip(rows):
    if not rows: return [], []
    x, y = zip(*rows)
    return list(x), list(y)

# ── Simulation runner (background thread) ────────────────────────────────────
PHASES = [
    "Kafka Ordering",
    "Pre-Prepare  →  Broadcast",
    "Prepare  →  Collect 2f+1",
    "Commit  →  Ledger Append",
    "Block Finalized ✓",
]

class SimRunner(threading.Thread):
    def __init__(self, log_cb, phase_cb, done_cb):
        super().__init__(daemon=True)
        self.log_cb   = log_cb
        self.phase_cb = phase_cb
        self.done_cb  = done_cb
        self.running  = False
        self._stop    = threading.Event()

    def run(self):
        self.running = True
        csvs = ['tps.csv', 'latency.csv', 'consensus.csv',
                'energy.csv', 'finality.csv', 'compression.csv']
        # Clear old data
        for f in csvs:
            open(f, 'w').close()

        for N in range(3, 20):
            if self._stop.is_set():
                break

            self.log_cb(f"[{datetime.now():%H:%M:%S}] Starting NS-3: txPerRound={N}")
            cmd = [
                ARGS.ns3bin, 'run',
                f'qchain-simulator --txPerRound={N} '
                f'--nodes={ARGS.nodes} '
                f'--time={ARGS.simtime} '
                f'--topology={ARGS.topology}'
            ]

            # Cycle through phases while NS-3 runs
            phase_idx = [0]
            def cycle_phase():
                while not proc_done.is_set():
                    self.phase_cb(PHASES[phase_idx[0] % len(PHASES)])
                    phase_idx[0] += 1
                    time.sleep(float(ARGS.simtime) / (len(PHASES) * 5))

            proc_done = threading.Event()
            pt = threading.Thread(target=cycle_phase, daemon=True)
            pt.start()

            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True
                )
                for line in proc.stdout:
                    line = line.strip()
                    if 'SUMMARY' in line or 'ERROR' in line:
                        self.log_cb(f"  {line}")
                proc.wait()
            except FileNotFoundError:
                self.log_cb(
                    f"[ERROR] NS-3 binary not found: {ARGS.ns3bin}\n"
                    "  Set --ns3bin=/path/to/ns3  or run from NS-3 source root.")
                proc_done.set()
                break
            finally:
                proc_done.set()

            self.phase_cb("Block Finalized ✓")
            self.log_cb(f"[{datetime.now():%H:%M:%S}] txPerRound={N} done")

        self.running = False
        self.done_cb()

    def stop(self):
        self._stop.set()

# ── Axis style helper ─────────────────────────────────────────────────────────
def _ax(ax, title='', xlabel='', ylabel=''):
    ax.clear()
    ax.set_facecolor(C['panel'])
    ax.tick_params(colors=C['light'], labelsize=7.5)
    ax.grid(True, alpha=0.35, color=C['grid'], linestyle='--')
    for sp in ax.spines.values():
        sp.set_color(C['border'])
    if title:
        ax.set_title(title, color=C['dark'], fontsize=9,
                     fontweight='bold', pad=5)
    if xlabel: ax.set_xlabel(xlabel, color=C['med'], fontsize=8)
    if ylabel: ax.set_ylabel(ylabel, color=C['med'], fontsize=8)

def _no_data(ax, msg="Waiting for simulation…"):
    ax.text(0.5, 0.5, msg, transform=ax.transAxes,
            ha='center', va='center', color=C['light'],
            fontsize=9, style='italic')

def _legend(ax, **kw):
    leg = ax.legend(fontsize=7.5, framealpha=0.9,
                    edgecolor=C['border'], **kw)
    for t in leg.get_texts():
        t.set_color(C['dark'])

# ── Main application ──────────────────────────────────────────────────────────
class App:
    def __init__(self, root):
        self.root    = root
        self.root.title(
            "Falcon-PBFT-Kafka  ·  Real-Time Benchmark Dashboard")
        self.root.geometry("1380x840")
        self.root.configure(bg=C['bg'])
        self.root.protocol("WM_DELETE_WINDOW", self._quit)

        self._phase  = "Idle"
        self._log    = deque(maxlen=50)
        self._runner = None

        self._build_ui()
        self.root.after(UPDATE_MS, self._refresh)

    # ── UI ────────────────────────────────────────────────────────────────────
    def _build_ui(self):
        sty = ttk.Style()
        sty.theme_use('clam')
        sty.configure('TNotebook',     background=C['bg'])
        sty.configure('TNotebook.Tab', background=C['panel'],
                       foreground=C['med'], padding=[10, 4])
        sty.map('TNotebook.Tab',
                background=[('selected', C['pbft'])],
                foreground=[('selected', 'white')])

        # Header
        hdr = tk.Frame(self.root, bg=C['bg'])
        hdr.pack(fill='x', padx=12, pady=(8, 4))
        tk.Label(hdr,
                 text='Falcon-PBFT-Kafka  Real-Time Benchmark',
                 bg=C['bg'], fg=C['dark'],
                 font=('Segoe UI', 14, 'bold')).pack(side='left')
        self._clock = tk.Label(hdr, text='', bg=C['bg'], fg=C['light'],
                                font=('Segoe UI', 9))
        self._clock.pack(side='right')
        self._tick_clock()

        # Controls
        ctrl = tk.Frame(self.root, bg=C['panel'], relief='flat', bd=1)
        ctrl.pack(fill='x', padx=12, pady=4)
        btn = dict(font=('Segoe UI', 9, 'bold'), bd=0, relief='flat',
                   padx=14, pady=5, cursor='hand2')

        self._btn_start = tk.Button(ctrl, text='▶  Start NS-3 Sweep',
                                     bg=C['pbft'], fg='white',
                                     command=self._start, **btn)
        self._btn_start.pack(side='left', padx=6, pady=6)

        self._btn_stop = tk.Button(ctrl, text='■  Stop',
                                    bg=C['med'], fg='white',
                                    command=self._stop_sim,
                                    state='disabled', **btn)
        self._btn_stop.pack(side='left', padx=4, pady=6)

        # Metric cards
        self._c_tps  = self._card(ctrl, 'TPS',      '—')
        self._c_lat  = self._card(ctrl, 'Latency',  '—')
        self._c_fin  = self._card(ctrl, 'Finality', '—')
        self._c_tx   = self._card(ctrl, 'Tx/Round', '—')

        self._phase_lbl = tk.Label(ctrl, text='  Phase: Idle  ',
                                    bg=C['panel'], fg=C['pbft'],
                                    font=('Segoe UI', 9, 'bold'))
        self._phase_lbl.pack(side='right', padx=12)

        # Notebook
        nb = ttk.Notebook(self.root)
        nb.pack(fill='both', expand=True, padx=12, pady=(0, 8))
        self._tabs = {}
        for name in ['Live Network', 'TPS', 'Compression',
                      'Latency / Finality', 'Energy', 'Topology']:
            f = ttk.Frame(nb)
            nb.add(f, text=f'  {name}  ')
            self._tabs[name] = f

        self._build_live_tab()
        self._build_tps_tab()
        self._build_comp_tab()
        self._build_perf_tab()
        self._build_energy_tab()
        self._build_topo_tab()

        # Status bar
        self._status = tk.Label(
            self.root,
            text=f'Ready.  NS-3 binary: {ARGS.ns3bin}  '
                 f'| Topology: {ARGS.topology}  '
                 f'| Sweep: txPerRound 3–19',
            bg=C['panel'], fg=C['light'],
            font=('Segoe UI', 8), anchor='w')
        self._status.pack(fill='x', padx=12, pady=(0, 4))

    def _card(self, parent, label, value):
        f = tk.Frame(parent, bg=C['panel'], padx=10, pady=4)
        f.pack(side='right', padx=2)
        tk.Label(f, text=label, bg=C['panel'], fg=C['light'],
                 font=('Segoe UI', 7)).pack()
        lbl = tk.Label(f, text=value, bg=C['panel'], fg=C['dark'],
                       font=('Segoe UI', 12, 'bold'))
        lbl.pack()
        return lbl

    def _make_fig(self, tab, nrows, ncols, figsize=(12, 5)):
        fig  = Figure(figsize=figsize, dpi=95, facecolor=C['bg'])
        axes = [fig.add_subplot(nrows, ncols, i+1)
                for i in range(nrows * ncols)]
        cnv  = FigureCanvasTkAgg(fig, tab)
        cnv.get_tk_widget().pack(fill='both', expand=True, padx=6, pady=6)
        return fig, axes, cnv

    # ── Tab builders ──────────────────────────────────────────────────────────
    def _build_live_tab(self):
        tab  = self._tabs['Live Network']
        pane = tk.PanedWindow(tab, orient='horizontal',
                               bg=C['bg'], sashwidth=4)
        pane.pack(fill='both', expand=True)
        left  = tk.Frame(pane, bg=C['bg'])
        right = tk.Frame(pane, bg=C['panel'])
        pane.add(left,  minsize=500)
        pane.add(right, minsize=300)

        fig = Figure(figsize=(6, 5), dpi=95, facecolor=C['bg'])
        self._live_ax  = fig.add_subplot(111)
        self._live_cnv = FigureCanvasTkAgg(fig, left)
        self._live_cnv.get_tk_widget().pack(fill='both', expand=True,
                                             padx=4, pady=4)
        self._live_fig = fig

        tk.Label(right, text='  Consensus Event Log',
                 bg=C['panel'], fg=C['dark'],
                 font=('Segoe UI', 9, 'bold'),
                 anchor='w').pack(fill='x', padx=8, pady=(8, 2))
        self._log_txt = tk.Text(right, bg=C['panel'], fg=C['med'],
                                 font=('Courier New', 8),
                                 relief='flat', state='disabled', wrap='word')
        sb = ttk.Scrollbar(right, command=self._log_txt.yview)
        self._log_txt.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        self._log_txt.pack(fill='both', expand=True, padx=8, pady=4)

        self._G, self._pos = self._build_mesh()

    def _build_mesh(self):
        G = nx.Graph()
        n = 10
        G.add_nodes_from(range(n))
        for i in range(n):
            for j in range(i+1, n): G.add_edge(i, j)
        return G, nx.circular_layout(G)

    def _build_tps_tab(self):
        self._tps_fig, self._tps_axes, self._tps_cnv = \
            self._make_fig(self._tabs['TPS'], 1, 1, (12, 5.5))

    def _build_comp_tab(self):
        self._comp_fig, self._comp_axes, self._comp_cnv = \
            self._make_fig(self._tabs['Compression'], 1, 2, (12, 5.5))

    def _build_perf_tab(self):
        self._perf_fig, self._perf_axes, self._perf_cnv = \
            self._make_fig(self._tabs['Latency / Finality'], 1, 2, (12, 5.5))

    def _build_energy_tab(self):
        self._enrg_fig, self._enrg_axes, self._enrg_cnv = \
            self._make_fig(self._tabs['Energy'], 1, 1, (12, 5.5))

    def _build_topo_tab(self):
        self._topo_fig, self._topo_axes, self._topo_cnv = \
            self._make_fig(self._tabs['Topology'], 1, 3, (14, 5))

    # ── Controls ──────────────────────────────────────────────────────────────
    def _start(self):
        self._btn_start.config(state='disabled')
        self._btn_stop.config(state='normal')
        self._runner = SimRunner(
            log_cb   = lambda msg: self._log.appendleft(msg),
            phase_cb = lambda ph:  setattr(self, '_phase', ph),
            done_cb  = self._sim_done,
        )
        self._runner.start()
        self._status.config(
            text='NS-3 running  ·  sweeping txPerRound 3 → 19  ·  '
                 f'topology={ARGS.topology}')

    def _stop_sim(self):
        if self._runner:
            self._runner.stop()
        self._btn_start.config(state='normal')
        self._btn_stop.config(state='disabled')
        self._status.config(text='Stopped.')

    def _sim_done(self):
        self.root.after(0, lambda: (
            self._btn_start.config(state='normal', text='▶  Run Again'),
            self._btn_stop.config(state='disabled'),
            self._status.config(text='Sweep complete. '
                                     'Run plot_results.py for full figures.'),
        ))

    def _quit(self):
        if self._runner: self._runner.stop()
        self.root.destroy()

    def _tick_clock(self):
        self._clock.config(text=datetime.now().strftime('%H:%M:%S'))
        self.root.after(1000, self._tick_clock)

    # ── Master refresh ────────────────────────────────────────────────────────
    def _refresh(self):
        try:
            self._draw_live()
            self._draw_tps()
            self._draw_comp()
            self._draw_perf()
            self._draw_energy()
            self._draw_topo()
            self._update_cards()
        except Exception as e:
            self._status.config(text=f'Draw error: {e}')
        self.root.after(UPDATE_MS, self._refresh)

    def _update_cards(self):
        tps_rows = read_csv_live('tps.csv')
        lat_rows = read_csv_live('latency.csv')
        fin_rows = read_csv_live('finality.csv')
        if tps_rows:
            self._c_tps.config(text=f'{tps_rows[-1][1]:.1f}')
            self._c_tx.config( text=str(int(tps_rows[-1][0])))
        if lat_rows:
            self._c_lat.config(text=f'{lat_rows[-1][1]*1000:.0f} ms')
        if fin_rows:
            self._c_fin.config(text=f'{fin_rows[-1][1]*1000:.0f} ms')
        self._phase_lbl.config(text=f'  {self._phase}  ')

        self._log_txt.config(state='normal')
        self._log_txt.delete('1.0', 'end')
        for line in self._log:
            self._log_txt.insert('end', line + '\n')
        self._log_txt.config(state='disabled')

        n = len(tps_rows)
        self._status.config(
            text=f'Running  ·  {n}/17 tx-count buckets filled  ·  '
                 f'Phase: {self._phase}  ·  '
                 f'{datetime.now():%H:%M:%S}')

    # ── Live network animation ────────────────────────────────────────────────
    def _draw_live(self):
        ax = self._live_ax
        ax.clear()
        ax.set_facecolor(C['bg'])
        tps_rows = read_csv_live('tps.csv')
        cur_n = int(tps_rows[-1][0]) if tps_rows else '—'
        ax.set_title(
            f'PBFT-Kafka Consensus  ·  txPerRound={cur_n}'
            f'  ·  {self._phase}',
            color=C['dark'], fontsize=9, fontweight='bold', pad=6)
        ax.axis('off')

        # Highlight nodes involved in current tx count
        active = set(range(min(cur_n if isinstance(cur_n, int) else 3, 10)))
        nc = [C['gold'] if i == 0 else
              C['bad']  if i in (1, 3) else
              C['pbft'] if i in active else
              C['border'] for i in range(10)]
        ec = [C['pbft'] if u in active and v in active else C['grid']
              for u, v in self._G.edges()]
        ew = [2.0 if u in active and v in active else 0.4
              for u, v in self._G.edges()]

        nx.draw_networkx_nodes(self._G, self._pos, node_color=nc,
                               node_size=500, ax=ax, alpha=0.92)
        nx.draw_networkx_edges(self._G, self._pos, edge_color=ec,
                               width=ew, ax=ax, alpha=0.7)
        nx.draw_networkx_labels(self._G, self._pos, ax=ax,
                                font_size=8, font_color='white',
                                font_weight='bold')

        legend_e = [
            mpatches.Patch(fc=C['gold'],   label='Primary (0)'),
            mpatches.Patch(fc=C['bad'],    label='Byzantine (1,3)'),
            mpatches.Patch(fc=C['pbft'],   label='Active'),
            mpatches.Patch(fc=C['border'], label='Standby'),
        ]
        ax.legend(handles=legend_e, loc='upper right',
                  fontsize=7, framealpha=0.85)
        self._live_cnv.draw_idle()

    # ── TPS chart ─────────────────────────────────────────────────────────────
    def _draw_tps(self):
        ax = self._tps_axes[0]
        _ax(ax, 'TPS vs Transaction Count\n'
                'Falcon-PBFT-Kafka vs PQ-DPoL Baseline',
            'Transaction Count per Block', 'TPS')

        ax.plot(DPOL_TX, DPOL_TPS, '-s', color=C['dpol'], lw=2, ms=6,
                label='PQ-DPoL / Falcon-512  (Kim et al. 2024, Table 4a)')

        rows = read_csv_live('tps.csv')
        if rows:
            tx, tps = unzip(rows)
            ax.plot(tx, tps, '-o', color=C['pbft'], lw=2, ms=6,
                    label='PBFT-Kafka (NS-3 live)')
            dpol_d = dict(zip(DPOL_TX, DPOL_TPS))
            common = sorted(set(tx) & set(DPOL_TX))
            if len(common) > 1:
                ay = [dict(zip(tx, tps))[n] for n in common]
                dy = [dpol_d[n] for n in common]
                ax.fill_between(common, dy, ay,
                                alpha=0.12, color=C['pbft'])
        else:
            _no_data(ax)

        ax.set_xlim(2.5, 19.5)
        ax.set_ylim(40, 260)
        ax.xaxis.set_major_locator(mticker.MultipleLocator(1))
        _legend(ax, loc='upper left')
        self._tps_fig.tight_layout(pad=2)
        self._tps_cnv.draw_idle()

    # ── Compression charts ────────────────────────────────────────────────────
    def _draw_comp(self):
        ax1, ax2 = self._comp_axes
        rows = read_csv_live('compression.csv')
        tx, comp = unzip(rows)

        # Panel A: vs estimated data size
        avg_tx_b = 224
        _ax(ax1, 'Compression Ratio vs Block Data Size\n'
                 '(Zstd / PBFT-Kafka  vs  Snappy / PQ-DPoL)',
            'Block Data Size (bytes)', 'Compression Ratio (%)')

        dpol_ds = list(range(20000, 110000, 10000))
        dpol_cr = [42.12 * (1 - math.exp(-ds / 35000)) for ds in dpol_ds]
        ax1.plot(dpol_ds, dpol_cr, '-s', color=C['dpol'], lw=2, ms=5,
                 label='PQ-DPoL (Snappy, Kim et al.)')
        ax1.axhline(42.12, color=C['dpol'], ls=':', alpha=0.5)

        if comp:
            ds_vals = [100 + int(n) * avg_tx_b for n in tx]
            ax1.plot(ds_vals, comp, '-o', color=C['pbft'], lw=2, ms=5,
                     label='PBFT-Kafka (Zstd)')
        else:
            _no_data(ax1)
        ax1.set_xlim(0, 5500)
        ax1.set_ylim(0, 55)
        _legend(ax1)

        # Panel B: vs tx count (bar)
        _ax(ax2, 'Compression Ratio vs Tx Count\n'
                 'Falcon-PBFT-Kafka (Zstd)',
            'Transaction Count per Block', 'Compression Ratio (%)')
        if comp:
            ax2.bar(tx, comp, color=C['comp'], alpha=0.8,
                    edgecolor='white', width=0.65)
            ax2.plot(tx, comp, '-o', color=C['comp'], lw=1.5, ms=5)
        else:
            _no_data(ax2)
        ax2.set_xlim(2, 20)
        ax2.set_ylim(0, 55)
        ax2.xaxis.set_major_locator(mticker.MultipleLocator(1))

        self._comp_fig.tight_layout(pad=2)
        self._comp_cnv.draw_idle()

    # ── Latency / Finality ────────────────────────────────────────────────────
    def _draw_perf(self):
        ax1, ax2 = self._perf_axes
        lat_rows = read_csv_live('latency.csv')
        fin_rows = read_csv_live('finality.csv')

        _ax(ax1, 'Latency vs Transaction Count\n'
                 r'$t_{finalize} - t_{propose}$  (Pre-Prepare → Ledger)',
            'Transaction Count per Block', 'Block Commit Latency (ms)')
        if lat_rows:
            tx, lat = unzip(lat_rows)
            ax1.plot(tx, [v*1000 for v in lat], '-o',
                     color=C['pbft'], lw=2, ms=6,
                     label='PBFT-Kafka (measured)')
        else:
            _no_data(ax1)
        ax1.set_xlim(2.5, 19.5)
        ax1.xaxis.set_major_locator(mticker.MultipleLocator(1))
        _legend(ax1, loc='upper left')

        _ax(ax2, 'Finality vs Transaction Count\n'
                 r'$t_{ledger} - t_{commit\_start}$',
            'Transaction Count per Block', 'Finality Time (ms)')
        if fin_rows:
            tx, fin = unzip(fin_rows)
            ax2.plot(tx, [v*1000 for v in fin], '-o',
                     color=C['pbft'], lw=2, ms=6,
                     label='PBFT-Kafka (measured)')
        else:
            _no_data(ax2)
        ax2.set_xlim(2.5, 19.5)
        ax2.xaxis.set_major_locator(mticker.MultipleLocator(1))
        _legend(ax2, loc='upper left')

        self._perf_fig.tight_layout(pad=2)
        self._perf_cnv.draw_idle()

    # ── Energy ────────────────────────────────────────────────────────────────
    def _draw_energy(self):
        ax = self._enrg_axes[0]
        _ax(ax, 'Energy Consumption vs Transaction Count\n'
                'Falcon-PBFT-Kafka  (25 nWh/byte · Falcon-512 model)',
            'Transaction Count per Block', 'Total Energy (μWh)')
        rows = read_csv_live('energy.csv')
        if rows:
            tx, eng = unzip(rows)
            eng_uWh = [v * 1e6 for v in eng]
            bars = ax.bar(tx, eng_uWh, color=C['energy'],
                          alpha=0.85, edgecolor='white', width=0.65)
            ax.plot(tx, eng_uWh, '-o', color=C['energy'], lw=1.5, ms=5)
            for bar, v in zip(bars, eng_uWh):
                ax.text(bar.get_x() + bar.get_width()/2,
                        v + max(eng_uWh)*0.01,
                        f'{v:.2f}', ha='center', va='bottom', fontsize=6.5)
        else:
            _no_data(ax)
        ax.set_xlim(2, 20)
        ax.xaxis.set_major_locator(mticker.MultipleLocator(1))
        self._enrg_fig.tight_layout(pad=2)
        self._enrg_cnv.draw_idle()

    # ── Topology diagrams ─────────────────────────────────────────────────────
    def _draw_topo(self):
        axes = self._topo_axes
        n = 10
        configs = [
            ('Mesh  (CSMA 100 Mbps)', 'mesh', C['mesh']),
            ('Star  (P2P  100 Mbps)', 'star', C['star']),
            ('Ring  (P2P  100 Mbps)', 'ring', C['ring']),
        ]
        for ax, (title, topo, colour) in zip(axes, configs):
            ax.clear()
            ax.set_facecolor(C['bg'])
            ax.set_title(title, color=C['dark'], fontsize=9,
                         fontweight='bold', pad=5)
            ax.axis('off')
            G = nx.Graph()
            G.add_nodes_from(range(n))
            if topo == 'mesh':
                for i in range(n):
                    for j in range(i+1, n): G.add_edge(i, j)
                pos = nx.circular_layout(G)
            elif topo == 'star':
                for i in range(1, n): G.add_edge(0, i)
                pos = {0: (0, 0)}
                for i in range(1, n):
                    a = 2 * math.pi * (i-1) / (n-1)
                    pos[i] = (math.cos(a), math.sin(a))
            else:
                for i in range(n): G.add_edge(i, (i+1) % n)
                pos = nx.circular_layout(G)
            nc = [C['gold'] if i == 0 else
                  C['bad']  if i in (1, 3) else
                  colour for i in range(n)]
            nx.draw_networkx_nodes(G, pos, node_color=nc,
                                   node_size=400, ax=ax, alpha=0.92)
            nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.35,
                                   edge_color='#95a5a6', width=0.9)
            nx.draw_networkx_labels(G, pos, ax=ax, font_size=7,
                                    font_color='white', font_weight='bold')

        self._topo_fig.tight_layout(pad=1.5)
        self._topo_cnv.draw_idle()

# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    root = tk.Tk()
    root.minsize(1100, 700)
    App(root)
    root.mainloop()
