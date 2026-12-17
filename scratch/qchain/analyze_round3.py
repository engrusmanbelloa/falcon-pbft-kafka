#!/usr/bin/env python3
"""Round 3, Table 4.5: Falcon vs ECDSA with fragmentation + full signatures.

usage: analyze_round3.py [round3-runs] [round2-runs] [out-dir]
  round3-runs  thesis-results/round3/runs   (run_round3.sh)
  round2-runs  thesis-results/runs          (run_thesis.sh, previous round)
  out-dir      thesis-results/round3        (sig_tables.md, pooled/*.csv)

Metrics per run (one seed), then mean +/- sample sd over seeds:
  blocks     distinct heights in the per-block CSV (out of 99 rounds)
  tps        Eq 3.48, mean over all rows of all nodes (thesis method)
  latency    mean over all rows (ms)
  finality   mean over all rows (ms); receipt-anchored, as the simulator logs it
  fin_t3     finality anchored at the primary's proposal time t3 (Eq 3.49):
             t3 = min over the height's rows of (time - finality), i.e. the
             primary's own row; fin_t3 = time - t3. Includes the time the
             Pre-Prepare (all its fragments) spends on the wire.
  frags      datagrams per Pre-Prepare copy (WIRE_STATS)
  pp_kb      Pre-Prepare size (KB), raw_kb block size, mb_round bytes sent per round
  incomplete fragmented messages never completed (lost fragment)
"""
import csv, glob, math, os, re, statistics as st, sys
from collections import defaultdict

R3 = sys.argv[1] if len(sys.argv) > 1 else "thesis-results/round3/runs"
R2 = sys.argv[2] if len(sys.argv) > 2 else "thesis-results/runs"
OUT = sys.argv[3] if len(sys.argv) > 3 else "thesis-results/round3"
COLS = ['time', 'tx_count', 'height', 'raw_size', 'compressed_size', 'compression_ratio',
        'storage_saving', 'tps', 'latency', 'finality', 'energy', 'nodes']
SIZES = [10, 15, 25, 50, 75, 100, 150, 200, 250, 500]
ROUNDS = 99
OLD = {  # thesis Table 4.5: Falcon TPS, ECDSA TPS, dTPS, F lat, E lat, dLat, F fin, E fin
    10: (1034, 1131, -8.5, 2741, 2733, 0.3, 15.68, 10.89), 15: (797, 1149, -30.6, 2622, 2609, 0.5, 19.62, 12.80),
    25: (1077, 1755, -38.6, 2377, 2359, 0.8, 24.22, 13.60), 50: (3769, 4049, -6.9, 1757, 1740, 1.0, 27.73, 15.05),
    75: (1890, 4719, -60.0, 1241, 1211, 2.5, 35.97, 16.81), 100: (7231, 11617, -37.8, 935, 912, 2.5, 32.41, 16.93),
    150: (2309, 5508, -58.1, 673, 626, 7.5, 47.92, 23.78), 200: (2457, 6187, -60.3, 542, 484, 12.1, 55.77, 27.31),
    250: (29536, 29243, 1.0, 383, 377, 1.6, 26.05, 20.13), 500: (70684, 55580, 27.2, 171, 202, -15.1, 26.70, 23.13)}


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [dict(zip(COLS, map(float, r))) for r in csv.reader(fh) if len(r) == 12]


def wire(d):
    s = open(f"{d}/stdout.txt").read()
    m = re.search(r"WIRE_STATS (.*)", s)
    out = {}
    if m:
        for kv in m.group(1).split():
            k, v = kv.split("=")
            out[k] = float(v)
    c = re.search(r"fork_heights=(\d+)", s)
    out['forks'] = int(c.group(1)) if c else None
    return out


def metrics(d):
    r = rows(f"{d}/blocks.csv")
    w = wire(d)
    m = dict(blocks=len({int(x['height']) for x in r}), forks=w.get('forks'))
    if r:
        m['tps'] = st.mean(x['tps'] for x in r)
        m['latency'] = 1000 * st.mean(x['latency'] for x in r)
        m['finality'] = 1000 * st.mean(x['finality'] for x in r)
        t3 = defaultdict(lambda: math.inf)
        for x in r:
            t3[x['height']] = min(t3[x['height']], x['time'] - x['finality'])
        m['fin_t3'] = 1000 * st.mean(x['time'] - t3[x['height']] for x in r)
        m['raw_kb'] = st.mean(x['raw_size'] for x in r) / 1000
        m['saving'] = st.mean(x['storage_saving'] for x in r)
    if 'frags_per_preprepare' in w:
        m['frags'] = w['frags_per_preprepare']
        m['pp_kb'] = w['preprepare_bytes'] / 1000
        m['mb_round'] = w['bytes_sent'] / ROUNDS / 1e6
        m['incomplete'] = w['incomplete']
    return m


def runs(base, cfg):
    ds = sorted(glob.glob(f"{base}/sigcmp/{cfg}_s*"), key=lambda p: int(p.rsplit('_s', 1)[1]))
    return [metrics(d) for d in ds]


def vals(rs, k):
    return [x[k] for x in rs if k in x and x[k] is not None and not math.isnan(x[k])]


def mean(v):
    return st.mean(v) if v else float('nan')


def ms(v, fmt=".1f"):
    if not v:
        return "n/a"
    return f"{st.mean(v):{fmt}} +/- {(st.stdev(v) if len(v) > 1 else 0):{fmt}}"


def blocked(rs):
    return mean(vals(rs, 'blocks')) < 0.5 * ROUNDS


def cell(rs, k, fmt=".1f"):
    return "BLOCKED" if blocked(rs) else ms(vals(rs, k), fmt)


def flag(old, new):
    if old is None or math.isnan(new) or old == 0:
        return ""
    c = 100 * (new - old) / abs(old)
    return f" **{c:+.1f}%**" if abs(c) > 2 else ""


D = {}
for tx in SIZES:
    for sc in ("falcon", "ecdsa"):
        D[(3, sc, tx)] = runs(R3, f"{sc}_tx{tx}")
        D[(2, sc, tx)] = runs(R2, f"{sc}_tx{tx}")

o = []
P = o.append
n3 = len(D[(3, 'falcon', 10)])
P(f"Round 3 = this run: fragmentation on, `--fullSigs=true`; {n3} seeds. "
  "Round 2 = previous re-run (no fragmentation, hex signatures, Kafka padding unsigned). "
  "Thesis = printed Table 4.5. BLOCKED = fewer than half the 99 rounds committed.\n")

P("### Committed blocks, Pre-Prepare size, fragments\n")
P("| Tx | Falcon blocks R2 / R3 | ECDSA blocks R2 / R3 | Falcon Pre-Prepare KB R3 | Falcon fragments per Pre-Prepare R3 | ECDSA Pre-Prepare KB R3 | ECDSA fragments R3 | Falcon MB sent per round R3 | ECDSA MB per round R3 | incomplete msgs (F / E) | forks |")
P("|---|---|---|---|---|---|---|---|---|---|---|")
for tx in SIZES:
    f2, f3, e2, e3 = D[(2, 'falcon', tx)], D[(3, 'falcon', tx)], D[(2, 'ecdsa', tx)], D[(3, 'ecdsa', tx)]
    forks = sum(x for x in vals(f3, 'forks') + vals(e3, 'forks'))
    P(f"| {tx} | {ms(vals(f2,'blocks'))} / {ms(vals(f3,'blocks'))} | {ms(vals(e2,'blocks'))} / {ms(vals(e3,'blocks'))} | "
      f"{ms(vals(f3,'pp_kb'))} | {ms(vals(f3,'frags'), '.0f')} | {ms(vals(e3,'pp_kb'))} | {ms(vals(e3,'frags'), '.0f')} | "
      f"{ms(vals(f3,'mb_round'), '.2f')} | {ms(vals(e3,'mb_round'), '.2f')} | "
      f"{sum(vals(f3,'incomplete')):.0f} / {sum(vals(e3,'incomplete')):.0f} | {forks} |")

P("\n### TPS (Eq 3.48, mean of rows)\n")
P("| Tx | Falcon thesis / R2 / R3 | ECDSA thesis / R2 / R3 | dTPS % (Falcon vs ECDSA) thesis / R2 / R3 |")
P("|---|---|---|---|")
summ = {}
for tx in SIZES:
    f2, f3, e2, e3 = D[(2, 'falcon', tx)], D[(3, 'falcon', tx)], D[(2, 'ecdsa', tx)], D[(3, 'ecdsa', tx)]
    def d(fr, er):
        if blocked(fr) or blocked(er):
            return "BLOCKED"
        v = [100 * (a - b) / b for a, b in zip(vals(fr, 'tps'), vals(er, 'tps'))]
        summ.setdefault(id(fr), v)
        return ms(v)
    o_ = OLD[tx]
    P(f"| {tx} | {o_[0]} / {cell(f2,'tps','.0f')} / {cell(f3,'tps','.0f')}{'' if blocked(f3) else flag(o_[0], mean(vals(f3,'tps')))} | "
      f"{o_[1]} / {cell(e2,'tps','.0f')} / {cell(e3,'tps','.0f')}{'' if blocked(e3) else flag(o_[1], mean(vals(e3,'tps')))} | "
      f"{o_[2]} / {d(f2,e2)} / {d(f3,e3)} |")

P("\n### Latency and finality (ms)\n")
P("| Tx | Falcon latency thesis / R2 / R3 | ECDSA latency thesis / R2 / R3 | Falcon finality thesis / R2 / R3 | ECDSA finality thesis / R2 / R3 | Falcon finality from t3, R3 | ECDSA finality from t3, R3 |")
P("|---|---|---|---|---|---|---|")
for tx in SIZES:
    f2, f3, e2, e3 = D[(2, 'falcon', tx)], D[(3, 'falcon', tx)], D[(2, 'ecdsa', tx)], D[(3, 'ecdsa', tx)]
    o_ = OLD[tx]
    P(f"| {tx} | {o_[3]} / {cell(f2,'latency','.0f')} / {cell(f3,'latency','.0f')} | "
      f"{o_[4]} / {cell(e2,'latency','.0f')} / {cell(e3,'latency','.0f')} | "
      f"{o_[6]} / {cell(f2,'finality','.2f')} / {cell(f3,'finality','.2f')}{'' if blocked(f3) else flag(o_[6], mean(vals(f3,'finality')))} | "
      f"{o_[7]} / {cell(e2,'finality','.2f')} / {cell(e3,'finality','.2f')}{'' if blocked(e3) else flag(o_[7], mean(vals(e3,'finality')))} | "
      f"{cell(f3,'fin_t3','.2f')} | {cell(e3,'fin_t3','.2f')} |")

# Summary values quoted in the thesis
P("\n### Summary values\n")
def per_seed_adv(tx, key='tps'):
    f, e = D[(3, 'falcon', tx)], D[(3, 'ecdsa', tx)]
    return [100 * (b - a) / a for a, b in zip(vals(f, key), vals(e, key))]  # ECDSA over Falcon
ok = [tx for tx in SIZES if not blocked(D[(3, 'falcon', tx)]) and not blocked(D[(3, 'ecdsa', tx)])]
le200 = [t for t in ok if t <= 200]
# Thesis definition (reproduces 37.6 from its Table 4.5): mean over sizes of
# -(TPS_F - TPS_E) / TPS_E, i.e. how far Falcon's TPS is below ECDSA's.
adv = [mean([100 * (D[(3,'ecdsa',t)][i]['tps'] - D[(3,'falcon',t)][i]['tps']) / D[(3,'ecdsa',t)][i]['tps']
             for t in le200]) for i in range(n3)]
fin = [mean([100 * (D[(3,'falcon',t)][i]['finality'] - D[(3,'ecdsa',t)][i]['finality']) / D[(3,'ecdsa',t)][i]['finality'] for t in ok]) for i in range(n3)]
fin3 = [mean([100 * (D[(3,'falcon',t)][i]['fin_t3'] - D[(3,'ecdsa',t)][i]['fin_t3']) / D[(3,'ecdsa',t)][i]['fin_t3'] for t in ok]) for i in range(n3)]
P(f"Measurable sizes (both schemes commit): {ok}.\n")
P("| Quantity | Thesis | Round 3 mean +/- sd |")
P("|---|---|---|")
P(f"| Falcon TPS below ECDSA, mean over sizes <= 200 tx, -(TPS_F - TPS_E) / TPS_E (thesis: \"ECDSA advantage\") | 37.6 % | {ms(adv)} % |")
for tx in (250, 500):
    v = [-x / (1 + x / 100) for x in per_seed_adv(tx)]  # (F - E) / E
    P(f"| Falcon vs ECDSA TPS at {tx} tx (TPS_F - TPS_E) / TPS_E | {OLD[tx][2]:+.1f} % | {ms(v)} % |")
P(f"| Falcon finality above ECDSA, mean over sizes (receipt-anchored, as logged) | 71.5 % | {ms(fin)} % |")
P(f"| Falcon finality above ECDSA, mean over sizes (anchored at t3) | - | {ms(fin3)} % |")
cross = [tx for tx in ok if mean(vals(D[(3,'falcon',tx)], 'tps')) > mean(vals(D[(3,'ecdsa',tx)], 'tps'))]
P(f"\nSizes where Falcon mean TPS exceeds ECDSA (round 3): {cross if cross else 'none'}.")
for tx in ok:
    f, e = vals(D[(3,'falcon',tx)], 'tps'), vals(D[(3,'ecdsa',tx)], 'tps')
    wins = sum(1 for a, b in zip(f, e) if a > b)
    P(f"- {tx} tx: Falcon > ECDSA in {wins} of {len(f)} seeds")

open(f"{OUT}/sig_tables.md", "w").write("\n".join(o) + "\n")
print("\n".join(o))

# Pooled CSVs for Figure 4.6 (plot-results.py format: one CSV, all rows, mean per tx_count)
os.makedirs(f"{OUT}/pooled", exist_ok=True)
for sc, name in (("falcon", "falcon_actual.csv"), ("ecdsa", "ecdsa_baseline.csv")):
    with open(f"{OUT}/pooled/{name}", "w") as fh:
        for tx in ok:
            for d in sorted(glob.glob(f"{R3}/sigcmp/{sc}_tx{tx}_s*")):
                fh.write(open(f"{d}/blocks.csv").read())
