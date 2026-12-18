#!/usr/bin/env python3
"""Chapter 4 re-run: per-seed metrics -> mean +/- sd, compared with the thesis.

usage: analyze_thesis.py [runs-dir] [pooled-dir] [out-md]
  runs-dir   thesis-results/runs   (written by run_thesis.sh)
  pooled-dir thesis-results/pooled (CSV inputs for plot-results.py --data-dir)
  out-md     THESIS_NUMBERS.md body (tables)

Every metric is computed the way the thesis computed it (plot-results.py):
mean over ALL rows of ALL nodes in the per-block CSV, per run. Each run is one
seed; the tables give mean +/- sample sd over seeds. A value is flagged when
|new mean - old| / |old| > 2 %.
"""
import csv, glob, math, os, re, statistics as st, sys
from collections import defaultdict

RUNS = sys.argv[1] if len(sys.argv) > 1 else "thesis-results/runs"
POOL = sys.argv[2] if len(sys.argv) > 2 else "thesis-results/pooled"
OUTMD = sys.argv[3] if len(sys.argv) > 3 else "thesis-results/tables.md"
COLS = ['time', 'tx_count', 'height', 'raw_size', 'compressed_size', 'compression_ratio',
        'storage_saving', 'tps', 'latency', 'finality', 'energy', 'nodes']
PQDPOL = dict(zip(range(3, 20), [62.86, 73.93, 84.18, 89.09, 94.04, 106.12, 110.90, 111.11,
                                 115.55, 126.06, 123.43, 125.85, 139.39, 133.87, 135.65,
                                 136.36, 136.26]))
out = []
P = out.append


# ------------------------------------------------------------------ helpers
def rows(path):
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [dict(zip(COLS, map(float, r))) for r in csv.reader(fh) if len(r) == 12]


def seeds(exp, cfg):
    ds = sorted(glob.glob(f"{RUNS}/{exp}/{cfg}_s*"), key=lambda p: int(p.rsplit('_s', 1)[1]))
    return ds


def per_run(exp, cfg, fn):
    """Apply fn(dir) to every seed directory; return list of values."""
    return [fn(d) for d in seeds(exp, cfg)]


def mean_rows(d, key, scale=1.0):
    r = rows(f"{d}/blocks.csv")
    return scale * st.mean(x[key] for x in r) if r else float('nan')


def heights(d):
    return len({int(x['height']) for x in rows(f"{d}/blocks.csv")})


def chain(d):
    m = re.search(r"fork_heights=(\d+)", open(f"{d}/stdout.txt").read())
    return int(m.group(1)) if m else None


def ms(v, fmt=".2f"):
    v = [x for x in v if x is not None and not (isinstance(x, float) and math.isnan(x))]
    if not v:
        return "n/a"
    s = st.stdev(v) if len(v) > 1 else 0.0
    return f"{st.mean(v):{fmt}} +/- {s:{fmt}}"


def mean(v):
    v = [x for x in v if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return st.mean(v) if v else float('nan')


def flag(old, new):
    if old is None or new is None or (isinstance(new, float) and math.isnan(new)):
        return ""
    if old == 0:
        return "**CHANGED**" if abs(new) > 1e-9 else ""
    d = 100 * (new - old) / abs(old)
    return f"**CHANGED {d:+.1f}%**" if abs(d) > 2 else f"{d:+.1f}%"


def row(label, old, vals, fmt=".2f", oldfmt=None):
    m = mean(vals)
    o = "-" if old is None else (f"{old:{oldfmt or fmt}}" if isinstance(old, (int, float)) else old)
    P(f"| {label} | {o} | {ms(vals, fmt)} | {flag(old if isinstance(old, (int, float)) else None, m)} |")
    return m


def header(title, note=None):
    P(f"\n### {title}\n")
    if note:
        P(note + "\n")
    P(f"| Quantity | Old (thesis) | New mean +/- sd ({len(seeds('sweep', 'tx3'))} seeds) | Change |")
    P("|---|---|---|---|")


def pool(exp, cfgs, dest):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w") as fo:
        for cfg in cfgs:
            for d in seeds(exp, cfg):
                p = f"{d}/blocks.csv"
                if os.path.exists(p):
                    fo.write(open(p).read())


# ------------------------------------------------------------------ 4.1.1 / Fig 4.1
header("Section 4.1.1 / Figure 4.1: Topology (15 tx, tau = 3 s, 300 s, fault-free)",
       "Old values: thesis text; TPS from the committed topo_*.csv (the figure).")
OLD_T = {'mesh': (24.2, 771.6, 98), 'star': (20.7, 862.9, 99), 'ring': (32.1, 459.4, 99)}
topo_fin = {}
for t in ['star', 'mesh', 'ring']:
    topo_fin[t] = row(f"{t} mean finality (ms)", OLD_T[t][0], per_run('topology', t, lambda d: mean_rows(d, 'finality', 1000)), ".2f", ".1f")
    row(f"{t} mean TPS (all rows)", OLD_T[t][1], per_run('topology', t, lambda d: mean_rows(d, 'tps')), ".1f")
    row(f"{t} committed blocks (of 99 rounds run)", OLD_T[t][2], per_run('topology', t, heights), ".1f", ".0f")
row("mesh - star finality gap (ms)", 3.5,
    [a - b for a, b in zip(per_run('topology', 'mesh', lambda d: mean_rows(d, 'finality', 1000)),
                           per_run('topology', 'star', lambda d: mean_rows(d, 'finality', 1000)))], ".2f", ".1f")
for t in ['mesh', 'star', 'ring']:
    pool('topology', [t], f"{POOL}/topo_{t}.csv")

# ------------------------------------------------------------------ Table 4.1 / 4.2 / 4.3
OLD_TPS = dict(zip(range(3, 20), [220.19, 288.16, 342.47, 414.94, 462.81, 479.48, 530.68, 592.36, 819.02,
                                  856.33, 971.27, 907.59, 796.59, 833.23, 832.06, 869.59, 906.04]))
OLD_LAT = dict(zip(range(3, 20), [2911.28, 2888.96, 2865.21, 2840.55, 2818.85, 2795.01, 2769.49, 2744.59,
                                  2719.00, 2694.00, 2669.80, 2645.31, 2621.46, 2597.01, 2573.08, 2548.81, 2524.18]))
P("\n### Table 4.1 / Figure 4.2: TPS vs PQ-DPoL (3-19 tx, tau = 3 s, 300 s, fault-free)\n")
P("PQ-DPoL values are published (Kim et al., 2024) and fixed. Improvement % = (ours - PQ-DPoL) / PQ-DPoL.\n")
P("| Tx | Old TPS | New TPS mean +/- sd | Change | Old improvement % | New improvement % | Committed blocks (of 99) |")
P("|---|---|---|---|---|---|---|")
new_tps, new_imp, old_imp = {}, {}, {}
for tx in range(3, 20):
    v = per_run('sweep', f"tx{tx}", lambda d: mean_rows(d, 'tps'))
    new_tps[tx] = mean(v)
    old_imp[tx] = 100 * (OLD_TPS[tx] - PQDPOL[tx]) / PQDPOL[tx]
    imps = [100 * (x - PQDPOL[tx]) / PQDPOL[tx] for x in v]
    new_imp[tx] = mean(imps)
    P(f"| {tx} | {OLD_TPS[tx]:.2f} | {ms(v)} | {flag(OLD_TPS[tx], new_tps[tx])} | {old_imp[tx]:.1f} | "
      f"{ms(imps, '.1f')} | {ms(per_run('sweep', f'tx{tx}', heights), '.1f')} |")
# averages per seed
seed_avg_tps, seed_avg_imp = [], []
for i in range(len(seeds('sweep', 'tx3'))):
    t = [mean_rows(seeds('sweep', f"tx{tx}")[i], 'tps') for tx in range(3, 20)]
    seed_avg_tps.append(st.mean(t))
    seed_avg_imp.append(st.mean(100 * (x - PQDPOL[tx]) / PQDPOL[tx] for x, tx in zip(t, range(3, 20))))
header("Table 4.1 averages (quoted in Abstract, 4.2.1, 5.2, 5.3)")
row("Average TPS, Falcon-PBFT-Kafka", 654.28, seed_avg_tps)
row("Average TPS, PQ-DPoL (published)", 112.04, [st.mean(PQDPOL.values())] * len(seed_avg_tps))
row("Average improvement, mean of per-row % (463.2%)", 463.2, seed_avg_imp, ".1f")
row("Improvement from column averages (483.9%)", 483.9,
    [100 * (a - 112.04) / 112.04 for a in seed_avg_tps], ".1f")
row("Improvement at 3 tx (250.3%)", 250.3, [100 * (mean_rows(d, 'tps') - PQDPOL[3]) / PQDPOL[3] for d in seeds('sweep', 'tx3')], ".1f")
row("TPS at 3 tx (220.19)", 220.19, per_run('sweep', 'tx3', lambda d: mean_rows(d, 'tps')))
row("TPS at 19 tx (906.04)", 906.04, per_run('sweep', 'tx19', lambda d: mean_rows(d, 'tps')))
mx = max(new_imp, key=new_imp.get)
P(f"| Maximum per-row improvement (old: 686.9% at 13 tx) | 686.9 at 13 | {new_imp[mx]:.1f} at {mx} tx | "
  f"{'**CHANGED**' if mx != 13 or abs(new_imp[mx]-686.9)/686.9 > 0.02 else ''} |")

header("Table 4.2 / Figure 4.3: Transaction latency (3-19 tx)")
seed_avg_lat = []
for tx in range(3, 20):
    row(f"latency at {tx} tx (ms)", OLD_LAT[tx], per_run('sweep', f"tx{tx}", lambda d: mean_rows(d, 'latency', 1000)))
for i in range(len(seeds('sweep', 'tx3'))):
    seed_avg_lat.append(st.mean(mean_rows(seeds('sweep', f"tx{tx}")[i], 'latency', 1000) for tx in range(3, 20)))
row("Average latency (ms)", 2719.21, seed_avg_lat)

header("Table 4.3 / Figure 4.4: Energy per block (Eq. 3.57; deterministic)",
       "Energy is computed by formula (5 uWh x Ntx + 1 uWh x 19 peers); the re-run only confirms the CSV matches.")
for tx in [3, 10, 15, 19]:
    row(f"energy per block at {tx} tx (uWh)", 5 * tx + 19, per_run('sweep', f"tx{tx}", lambda d: mean_rows(d, 'energy', 1e6)), ".2f", ".0f")
row("Average energy per block (uWh)", 74.0, [st.mean(mean_rows(seeds('sweep', f"tx{tx}")[i], 'energy', 1e6) for tx in range(3, 20))
                                            for i in range(len(seeds('sweep', 'tx3')))])
pool('sweep', [f"tx{tx}" for tx in range(3, 20)], f"{POOL}/pq_dpol_baseline.csv")

# ------------------------------------------------------------------ Table 4.4
OLD_F = {5: 5.11, 10: 11.59, 20: 24.20, 50: 89.98}
header("Table 4.4 / Figure 4.5: Finality vs validators (15 tx, tau = 2.0 s, 60 s, fault-free)")
fin = {}
for n in [5, 10, 20, 50]:
    fin[n] = per_run('finality', f"n{n}", lambda d: mean_rows(d, 'finality', 1000))
    row(f"finality, {n} validators (ms)", OLD_F[n], fin[n])
    row(f"committed blocks, {n} validators (of 29 rounds run)", None, per_run('finality', f"n{n}", heights), ".1f")
k = len(fin[5])
row("Improvement vs PoTE at 5 validators, (50 - x)/50 (%)", 89.8, [100 * (50 - x) / 50 for x in fin[5]], ".1f")
row("Improvement vs PoTE at 50 validators, (90 - x)/90 (%)", 0.0, [100 * (90 - x) / 90 for x in fin[50]], ".1f")
# The thesis "Average" row (47.55 ms vs PoTE 70 ms, 32.1 %) is the mean of the
# 5- and 50-validator points only: (5.11 + 89.98) / 2 = 47.545. The mean of
# all four of its values is 32.72 ms. Both are reported.
row("Table 'Average' = mean of 5 and 50 validators (ms)", 47.55, [(fin[5][i] + fin[50][i]) / 2 for i in range(k)])
row("Improvement vs PoTE average 70 ms, same two points (%)", 32.1, [100 * (70 - (fin[5][i] + fin[50][i]) / 2) / 70 for i in range(k)], ".1f")
row("For reference: mean of all four finality values (ms) (thesis values give 32.72)", 32.72, [st.mean(fin[n][i] for n in fin) for i in range(k)])
row("Finality growth 5 -> 50 validators (x-fold)", 17.6, [fin[50][i] / fin[5][i] for i in range(k)], ".2f", ".1f")
row("Scaling exponent b in finality ~ n^b, log(f50/f5)/log(10)", 1.25,
    [math.log(fin[50][i] / fin[5][i]) / math.log(10) for i in range(k)], ".3f", ".2f")
def rng(d, f):
    r = rows(f"{d}/blocks.csv"); return f(1000 * x['finality'] for x in r) if r else float('nan')
row("Finality range at 20 validators: minimum row (ms)", 9.48, per_run('finality', 'n20', lambda d: rng(d, min)))
row("Finality range at 20 validators: maximum row (ms)", 55.57, per_run('finality', 'n20', lambda d: rng(d, max)))
pool('finality', [f"n{n}" for n in [5, 10, 20, 50]], f"{POOL}/pote_node_scaling.csv")

# ------------------------------------------------------------------ Table 4.5
OLD_S = {  # tx: Falcon TPS, ECDSA TPS, dTPS, F lat, E lat, dLat, F fin, E fin
    10: (1034, 1131, -8.5, 2741, 2733, 0.3, 15.68, 10.89), 15: (797, 1149, -30.6, 2622, 2609, 0.5, 19.62, 12.80),
    25: (1077, 1755, -38.6, 2377, 2359, 0.8, 24.22, 13.60), 50: (3769, 4049, -6.9, 1757, 1740, 1.0, 27.73, 15.05),
    75: (1890, 4719, -60.0, 1241, 1211, 2.5, 35.97, 16.81), 100: (7231, 11617, -37.8, 935, 912, 2.5, 32.41, 16.93),
    150: (2309, 5508, -58.1, 673, 626, 7.5, 47.92, 23.78), 200: (2457, 6187, -60.3, 542, 484, 12.1, 55.77, 27.31),
    250: (29536, 29243, 1.0, 383, 377, 1.6, 26.05, 20.13), 500: (70684, 55580, 27.2, 171, 202, -15.1, 26.70, 23.13)}
P("\n### Table 4.5 / Figure 4.6: Falcon-512 vs ECDSA (tau = 3 s, 300 s, fault-free)\n")
P("Committed blocks are out of 99 rounds run. **BLOCKED** = fewer than half the rounds committed: at "
  "tau = 3 s about 300 gossip transactions, each carrying a 1.4 KB Falcon signature, reach the primary per "
  "round, so a Falcon block with more than about 45 of them exceeds the 65,507-byte UDP datagram limit "
  "and cannot be broadcast. Such a configuration measures a failure, not a throughput; it is left out of "
  "the averages below and of the regenerated Figure 4.6.\n")
P("| Tx | Falcon blocks | ECDSA blocks | Falcon TPS old / new | ECDSA TPS old / new | dTPS % old / new | "
  "Falcon lat ms old / new | ECDSA lat ms old / new | Falcon fin ms old / new | ECDSA fin ms old / new |")
P("|---|---|---|---|---|---|---|---|---|---|")
SIZES = [10, 15, 25, 50, 75, 100, 150, 200, 250, 500]
def ok(cfg):
    return mean(per_run('sigcmp', cfg, heights)) >= 0.5 * 99
usable = {tx: ok(f"falcon_tx{tx}") and ok(f"ecdsa_tx{tx}") for tx in SIZES}
def cell(old, cfg, key, sc=1.0, fmt='.1f'):
    if not ok(cfg):
        return f"{old} / BLOCKED"
    v = per_run('sigcmp', cfg, lambda d: mean_rows(d, key, sc))
    f_ = flag(old, mean(v))
    return f"{old} / {ms(v, fmt)}" + (f" {f_.replace('**', '')}" if f_.startswith('**') else '')
adv = defaultdict(list)
for tx in SIZES:
    o = OLD_S[tx]
    fc, ec = f"falcon_tx{tx}", f"ecdsa_tx{tx}"
    if usable[tx]:
        ft = per_run('sigcmp', fc, lambda d: mean_rows(d, 'tps'))
        et = per_run('sigcmp', ec, lambda d: mean_rows(d, 'tps'))
        dt = [100 * (a - b) / b for a, b in zip(ft, et)]
        if tx <= 200:
            for i, x in enumerate(dt):
                adv[i].append(x)
        dts = ms(dt, '.1f')
    else:
        dts = "BLOCKED"
    P(f"| {tx} | {ms(per_run('sigcmp', fc, heights), '.1f')} | {ms(per_run('sigcmp', ec, heights), '.1f')} | "
      f"{cell(o[0], fc, 'tps')} | {cell(o[1], ec, 'tps')} | {o[2]} / {dts} | {cell(o[3], fc, 'latency', 1000)} | "
      f"{cell(o[4], ec, 'latency', 1000)} | {cell(o[6], fc, 'finality', 1000, '.2f')} | {cell(o[7], ec, 'finality', 1000, '.2f')} |")
used = [tx for tx in SIZES if usable[tx]]
header("Table 4.5 / 4.6 summary values (quoted in Abstract, 4.2.5, Table 4.6)",
       f"Computed over the sizes where both schemes commit: {', '.join(map(str, used))} tx. "
       "The old values used all sizes up to 200 (37.6 %) or all ten sizes (71.5 %).")
row(f"Avg ECDSA TPS advantage, sizes <= 200 tx where measurable (old: 37.6%)", 37.6,
    [-st.mean(adv[i]) for i in sorted(adv)], ".1f")
P(f"| Falcon vs ECDSA TPS at 500 tx (old: +27.2%) | 27.2 | {'BLOCKED: Falcon cannot broadcast 500-tx blocks' if not usable[500] else 'see table'} | **CHANGED** |")
P(f"| Falcon vs ECDSA TPS at 250 tx (old: parity, +1.0%) | 1.0 | {'BLOCKED' if not usable[250] else 'see table'} | **CHANGED** |")
nseed = len(seeds('sigcmp', 'falcon_tx10'))
fdiff = []
for i in range(nseed):
    v = []
    for tx in used:
        f_ = mean_rows(seeds('sigcmp', f"falcon_tx{tx}")[i], 'finality')
        e_ = mean_rows(seeds('sigcmp', f"ecdsa_tx{tx}")[i], 'finality')
        v.append(100 * (f_ - e_) / e_)
    fdiff.append(st.mean(v) if v else float('nan'))
row("Falcon finality higher than ECDSA, average over measurable sizes (old: 71.5%, all sizes)", 71.5, fdiff, ".1f")
pool('sigcmp', [f"falcon_tx{t}" for t in used], f"{POOL}/falcon_actual.csv")
pool('sigcmp', [f"ecdsa_tx{t}" for t in used], f"{POOL}/ecdsa_baseline.csv")

# ------------------------------------------------------------------ latency vs load
P("\n### Latency vs load (Falcon, tau = 0.5 s, 60 s; not a numbered thesis table)\n")
P("Old values from the committed csv/latency_vs_load.csv. Committed blocks are out of 117 rounds run.\n")
OLD_L = {50: (64.43, 12.72), 100: (40.70, 15.04), 250: (29.92, 19.66), 500: (27.82, 22.69), 1000: (29.10, 26.53)}
P("At tau = 0.5 s only about 50 gossip (Falcon-signed) transactions reach the primary per round; the rest of "
  "each block is Kafka padding, which carries no Falcon signature, so blocks stay under the UDP limit up to "
  "about 500 tx. BLOCKED = fewer than half the rounds committed.\n")
P("| Tx | Committed blocks | Latency ms old / new | Finality ms old / new |")
P("|---|---|---|---|")
lat_ok = []
for tx in OLD_L:
    h = per_run('latload', f'tx{tx}', heights)
    good = mean(h) >= 0.5 * 117
    if good:
        lat_ok.append(tx)
    lv = per_run('latload', f'tx{tx}', lambda d: mean_rows(d, 'latency', 1000))
    fv = per_run('latload', f'tx{tx}', lambda d: mean_rows(d, 'finality', 1000))
    P(f"| {tx} | {ms(h, '.1f')} | {OLD_L[tx][0]} / {ms(lv) + ' ' + flag(OLD_L[tx][0], mean(lv)) if good else 'BLOCKED'} | "
      f"{OLD_L[tx][1]} / {ms(fv) + ' ' + flag(OLD_L[tx][1], mean(fv)) if good else 'BLOCKED'} |")
pool('latload', [f"tx{t}" for t in lat_ok], f"{POOL}/latency_vs_load.csv")

# ------------------------------------------------------------------ quantum
def qa(d, pre):
    with open(f"{d}/attack_ts.csv") as fh:
        r = [(float(a), float(b)) for a, b, *_ in csv.reader(fh)]
    sel = [t for tm, t in r if (tm < 150 if pre else tm > 181)]
    return st.mean(sel) if sel else float('nan')
def blk_tps(d, pre):
    r = rows(f"{d}/blocks.csv")
    sel = [x['tps'] for x in r if (x['time'] < 150 if pre else x['time'] >= 150)]
    return st.mean(sel) if sel else 0.0
header("Section 4.3.2 / Figure 4.11: Quantum attack (15 tx, tau = 3 s, attack at 150 s of 300 s, f = 6)",
       "The figure plots the time series written by SampleMetrics(): committed tx per 30 s window / 30 s. "
       "**The thesis values (ECDSA 130-140, Falcon ~115 TPS) match the hard-coded arrays in the commented-out "
       "plotting code, not the committed simulation output** (csv_2/qa_*.csv: 4.5-5 tx/s).")
row("ECDSA committed tx/s before attack (thesis: 130-140)", 135.0, per_run('quantum', 'falcon_false', lambda d: qa(d, True)))
row("ECDSA committed tx/s after attack (thesis: 0)", 0.0, per_run('quantum', 'falcon_false', lambda d: qa(d, False)))
row("Falcon committed tx/s before attack (thesis: ~115)", 115.0, per_run('quantum', 'falcon_true', lambda d: qa(d, True)))
row("Falcon committed tx/s after attack (thesis: 110-115; Table 4.6: 114.5)", 114.5, per_run('quantum', 'falcon_true', lambda d: qa(d, False)))
row("For reference: Falcon per-block TPS (Eq. 3.56) before attack", None, per_run('quantum', 'falcon_true', lambda d: blk_tps(d, True)), ".1f")
row("For reference: Falcon per-block TPS (Eq. 3.56) after attack", None, per_run('quantum', 'falcon_true', lambda d: blk_tps(d, False)), ".1f")
row("For reference: ECDSA per-block TPS (Eq. 3.56) before attack", None, per_run('quantum', 'falcon_false', lambda d: blk_tps(d, True)), ".1f")
row("ECDSA blocks committed after attack", 0.0, per_run('quantum', 'falcon_false', lambda d: len({int(x['height']) for x in rows(f'{d}/blocks.csv') if x['time'] >= 150})), ".1f", ".0f")
for fal, name in [('true', 'qa_falcon.csv'), ('false', 'qa_ecdsa.csv')]:
    acc = defaultdict(list)
    for d in seeds('quantum', f"falcon_{fal}"):
        for r in csv.reader(open(f"{d}/attack_ts.csv")):
            acc[float(r[0])].append((float(r[1]), r[2], r[3]))
    with open(f"{POOL}/{name}", "w") as fo:
        for t in sorted(acc):
            fo.write(f"{t:g},{st.mean(x[0] for x in acc[t]):g},{acc[t][0][1]},{acc[t][0][2]}\n")

# ------------------------------------------------------------------ Byzantine
RR = 199
header("Section 4.3.1 / Figure 4.10: Byzantine (15 tx, tau = 3 s, 600 s, clearMempool=false)",
       f"Ratios are now over the {RR} rounds actually run (the thesis divided by 200). "
       "The thesis-method ratio over 200 is shown too, for comparison with the old values.")
for cfg, lab, o in [('clean', 'fault-free', (198, 99.0, 24.18, 762.0)), ('tamper_off', 'Byzantine', (191, 95.5, 24.25, 762.1))]:
    h = per_run('byzantine', cfg, heights)
    row(f"{lab}: committed blocks", o[0], h, ".1f", ".0f")
    row(f"{lab}: success ratio, of {RR} rounds run (%)", o[1], [100 * x / RR for x in h], ".2f", ".1f")
    row(f"{lab}: success ratio, heights / 200 (old method) (%)", o[1], [100 * x / 200 for x in h], ".2f", ".1f")
    row(f"{lab}: mean finality, all rows (ms)", o[2], per_run('byzantine', cfg, lambda d: mean_rows(d, 'finality', 1000)))
    row(f"{lab}: mean TPS, all rows", o[3], per_run('byzantine', cfg, lambda d: mean_rows(d, 'tps')), ".1f")
    row(f"{lab}: forked heights", 0, per_run('byzantine', cfg, chain), ".1f", ".0f")
hc, hb = per_run('byzantine', 'clean', heights), per_run('byzantine', 'tamper_off', heights)
row("Rounds lost to Byzantine primaries (fault-free - Byzantine)", 7, [a - b for a, b in zip(hc, hb)], ".1f", ".0f")
fc = per_run('byzantine', 'clean', lambda d: mean_rows(d, 'finality'))
fb = per_run('byzantine', 'tamper_off', lambda d: mean_rows(d, 'finality'))
row("Finality difference Byzantine vs fault-free (%)", 0.3, [100 * (b - a) / a for a, b in zip(fc, fb)], ".2f", ".1f")
P(f"| Expected corrupted proposals, rounds x 6/20 x 0.15 | 200 x 6/20 x 0.15 = 9 | {RR} x 6/20 x 0.15 = {RR*6/20*0.15:.2f} | |")
ho = per_run('byzantine', 'tamper_on', heights)
row("With eligibility (K = 50): committed blocks", None, ho, ".1f")
row(f"With eligibility (K = 50): success ratio, of {RR} rounds (%)", None, [100 * x / RR for x in ho], ".2f")
row("With eligibility (K = 50): forked heights", None, per_run('byzantine', 'tamper_on', chain), ".1f")
os.makedirs(f"{POOL}/byz", exist_ok=True)
for cfg in ['clean', 'tamper_off', 'tamper_on']:
    for d in seeds('byzantine', cfg):
        s = d.rsplit('_s', 1)[1]
        open(f"{POOL}/byz/{cfg}_s{s}.csv", "w").write(open(f"{d}/blocks.csv").read())

# ------------------------------------------------------------------ measured compression (info)
P("\n### For reference: Zstd compression actually measured on simulated blocks (3-19 tx)\n")
P("| Tx | Raw block (bytes) | Measured CR | Measured saving % |")
P("|---|---|---|---|")
for tx in [3, 10, 15, 19]:
    P(f"| {tx} | {ms(per_run('sweep', f'tx{tx}', lambda d: mean_rows(d, 'raw_size')), '.0f')} | "
      f"{ms(per_run('sweep', f'tx{tx}', lambda d: mean_rows(d, 'compression_ratio')), '.3f')} | "
      f"{ms(per_run('sweep', f'tx{tx}', lambda d: mean_rows(d, 'storage_saving')), '.1f')} |")

open(OUTMD, "w").write("\n".join(out) + "\n")
print(f"wrote {OUTMD}; pooled CSVs in {POOL}")
