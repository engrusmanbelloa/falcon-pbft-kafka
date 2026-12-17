#!/usr/bin/env python3
"""Summarise the eligibility experiments produced by run_eligibility.sh.

usage: analyze_eligibility.py [runs-dir] [num-seeds]

Two measurement conventions are reported:
  * logging node: node 19's per-round CSV (rounds.csv). "Committed" = node 19's
    chain grew in that round. Finality / TPS = that node's values.
  * thesis method: what plot-results.py computes from the per-block CSV
    (blocks.csv): committed = distinct heights, ratio = heights / 200
    (int(600/3)), finality and TPS = mean over ALL rows of ALL 20 nodes.
"""
import csv, os, re, statistics as st, sys
from collections import Counter, defaultdict

root = sys.argv[1] if len(sys.argv) > 1 else "eligibility-results/runs"
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SEEDS = range(1, NS + 1)
TAU, TX, F, NODES = 3.0, 15, 6, 20


def rounds(name):
    with open(os.path.join(root, name, "rounds.csv")) as fh:
        return list(csv.DictReader(fh))


def chain_check(name):
    txt = open(os.path.join(root, name, "stdout.txt")).read()
    m = re.search(r"CHAIN_CHECK .*fork_heights=(\d+) prev_hash_rejects=(\d+)"
                  r" out_of_turn_rejects=(\d+)", txt)
    if not m:
        raise SystemExit(f"{name}: no CHAIN_CHECK line (run aborted?)")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def metrics(name):
    rows = rounds(name)
    n = len(rows)
    com = [r for r in rows if r["committed"] == "1"]
    blk = list(csv.reader(open(os.path.join(root, name, "blocks.csv"))))
    forks, rejects, oot = chain_check(name)
    inval = sum(r["invalid_proposal"] == "1" for r in rows)
    missed = sum(r["missed_proposal"] == "1" for r in rows)
    lost = n - len(com)
    return dict(
        rounds=n, committed=len(com), lost=lost, ratio=len(com) / n,
        lost_invalid=sum(r["invalid_proposal"] == "1" and r["committed"] == "0" for r in rows),
        lost_missed=sum(r["missed_proposal"] == "1" and r["committed"] == "0" for r in rows),
        inval=inval, missed=missed,
        conflict_rounds=sum(int(r["conflicting_voters"]) > 0 for r in rows),
        lost_other=sum(r["committed"] == "0" and r["invalid_proposal"] == "0"
                       and r["missed_proposal"] == "0" for r in rows),
        fin=st.mean(float(r["finality_ms"]) for r in com),
        tps=st.mean(float(r["tps"]) for r in com),
        thr=len(com) * TX / (n * TAU),
        byzp=sum(int(r["primary"]) < F for r in rows),
        mean_E=st.mean(int(r["E_size"]) for r in rows),
        excl_rounds=sum(r["E_size"] != str(NODES) for r in rows),
        excl_ids=Counter(x for r in rows for x in r["excluded"].split(";") if x),
        honest_excl=sum(int(x) >= F for r in rows for x in r["excluded"].split(";") if x),
        forks=forks, rejects=rejects, oot=oot,
        # thesis method (plot-results.py)
        t_heights=len({int(b[2]) for b in blk}),
        t_ratio=len({int(b[2]) for b in blk}) / 200,
        t_fin=1000 * st.mean(float(b[9]) for b in blk),
        t_tps=st.mean(float(b[7]) for b in blk),
        t_lat=st.mean(float(b[8]) for b in blk),
        by_primary=[(int(r["primary"]), float(r["finality_ms"])) for r in com],
    )


def ms(vals, fmt):
    vals = [v for v in vals if v is not None]
    m = st.mean(vals)
    s = st.stdev(vals) if len(vals) > 1 else 0.0
    return f"{m:{fmt}} +/- {s:{fmt}}"


def table(cfgs, cols, res):
    out = ["| Metric | " + " | ".join(l for _, l in cfgs) + " |",
           "|---|" + "---|" * len(cfgs)]
    for k, label, fmt in cols:
        out.append(f"| {label} | " + " | ".join(ms([m[k] for m in res[c]], fmt)
                                                  for c, _ in cfgs) + " |")
    return "\n".join(out)


ALL = ["clean_off", "clean_on", "byz_off", "byz_on_K20", "byz_on_K50", "byz_on_K100",
       "withhold_off", "withhold_on", "equiv_off", "equiv_on"]
res = {c: [metrics(f"{c}_s{s}") for s in SEEDS] for c in ALL}

# ---------------------------------------------------------------- (a)
print(f"## (a) Fault-free check, seeds 1-{NS}\n")
print("| Seed | Lost OFF | Lost ON | Forks OFF/ON | Primary sequence identical | rounds.csv & blocks.csv identical |")
print("|---|---|---|---|---|---|")
for s in SEEDS:
    a, b = rounds(f"clean_off_s{s}"), rounds(f"clean_on_s{s}")
    same_p = [r["primary"] for r in a] == [r["primary"] for r in b]
    ident = all(open(os.path.join(root, f"clean_off_s{s}", f), "rb").read() ==
                open(os.path.join(root, f"clean_on_s{s}", f), "rb").read()
                for f in ("rounds.csv", "blocks.csv"))
    ma, mb = res["clean_off"][s - 1], res["clean_on"][s - 1]
    print(f"| {s} | {ma['lost']} | {mb['lost']} | {ma['forks']}/{mb['forks']} | "
          f"{'yes' if same_p else 'NO'} | {'yes' if ident else 'NO'} |")

# ---------------------------------------------------------------- (b)/(c)
cfg_b = [("byz_off", "Eligibility OFF"), ("byz_on_K20", "ON, K=20"),
         ("byz_on_K50", "ON, K=50"), ("byz_on_K100", "ON, K=100")]
cols_b = [("lost", "Rounds lost (of 199)", ".1f"),
          ("lost_invalid", "  of which invalid proposal", ".1f"),
          ("lost_other", "  of which other cause", ".1f"),
          ("ratio", "Committed ratio", ".3f"),
          ("fin", "Mean finality, node 19 (ms)", ".2f"),
          ("tps", "Mean per-block TPS, node 19", ".1f"),
          ("thr", "Committed tx/s (15 x committed / 597 s)", ".3f"),
          ("byzp", "Rounds with a Byzantine primary", ".1f"),
          ("mean_E", "Mean |E(r)|", ".2f"),
          ("excl_rounds", "Rounds with |E(r)| < 20", ".1f"),
          ("honest_excl", "Honest node-rounds excluded", ".1f"),
          ("forks", "Forked heights", ".1f")]
print(f"\n## (b)/(c) Tampering Byzantine primaries (6 nodes), seeds 1-{NS}, mean +/- sd\n")
print(table(cfg_b, cols_b, res))

print("\n### Per seed: rounds lost (invalid / other)\n")
print("| Seed | " + " | ".join(l for _, l in cfg_b) + " |")
print("|---|" + "---|" * len(cfg_b))
for s in SEEDS:
    print(f"| {s} | " + " | ".join(
        f"{res[c][s-1]['lost']} ({res[c][s-1]['lost_invalid']} / {res[c][s-1]['lost_other']})"
        for c, _ in cfg_b) + " |")

print("\n### Paired difference ON - OFF (same seed), invalid-proposal losses\n")
for c, l in cfg_b[1:]:
    d = [res[c][i]["lost_invalid"] - res["byz_off"][i]["lost_invalid"] for i in range(NS)]
    se = st.stdev(d) / len(d) ** 0.5
    print(f"- {l}: mean {st.mean(d):+.2f}, sd {st.stdev(d):.2f}, "
          f"95% CI approx [{st.mean(d) - 2.262 * se:+.2f}, {st.mean(d) + 2.262 * se:+.2f}] (t, df=9)")

print("\n### Which node was excluded (node-rounds, summed over seeds)\n")
for c, l in cfg_b[1:]:
    tot = Counter()
    for m in res[c]:
        tot.update(m["excl_ids"])
    print(f"- {l}: " + ", ".join(f"node {k}: {v}" for k, v in sorted(tot.items(), key=lambda x: int(x[0]))))

# ---------------------------------------------------------------- finality composition
print("\n### Why finality differs ON vs OFF: node-19 finality by primary id (fault-free OFF runs)\n")
byp = defaultdict(list)
for m in res["clean_off"]:
    for p, fin in m["by_primary"]:
        byp[p].append(fin)
print("| Primary | " + " | ".join(str(p) for p in sorted(byp)) + " |")
print("|---|" + "---|" * len(byp))
print("| Mean finality (ms) | " + " | ".join(f"{st.mean(byp[p]):.1f}" for p in sorted(byp)) + " |")
lo = st.mean(v for p in byp if p < F for v in byp[p])
hi = st.mean(v for p in byp if p >= F for v in byp[p])
print(f"\nMean over primaries 0-5: {lo:.2f} ms; over primaries 6-19: {hi:.2f} ms.")

# ---------------------------------------------------------------- (d)
cfg_d = [("clean_off", "Fault-free"), ("byz_off", "Byzantine (f=6, tamper)")]
cols_d = [("t_heights", "Committed blocks (distinct heights)", ".1f"),
          ("t_ratio", "Round success ratio, heights / 200 (thesis method)", ".3f"),
          ("ratio", "Committed ratio, of 199 rounds actually run", ".3f"),
          ("lost", "Rounds lost (of 199)", ".1f"),
          ("t_fin", "Mean finality, all rows (ms) (thesis method)", ".2f"),
          ("t_tps", "Mean TPS, all rows (thesis method)", ".1f"),
          ("t_lat", "Mean total latency, all rows (s)", ".1f"),
          ("fin", "Mean finality, node 19 (ms)", ".2f"),
          ("tps", "Mean TPS, node 19", ".1f"),
          ("forks", "Forked heights", ".1f"),
          ("rejects", "Linkage (previousHash) rejections", ".1f"),
          ("oot", "Out-of-turn Pre-Prepares rejected", ".1f")]
print(f"\n## (d) Corrected baseline for Section 4.3.1 (eligibility OFF, bugs fixed), seeds 1-{NS}\n")
print(table(cfg_d, cols_d, res))
print("\nSeed 1 alone (the seed the thesis used):\n")
print("| Metric | Fault-free | Byzantine |\n|---|---|---|")
for k, label, fmt in cols_d:
    print(f"| {label} | {res['clean_off'][0][k]:{fmt}} | {res['byz_off'][0][k]:{fmt}} |")

# ---------------------------------------------------------------- (e)
cfg_e = [("withhold_off", "Withhold, OFF"), ("withhold_on", "Withhold, ON"),
         ("equiv_off", "Equivocate, OFF"), ("equiv_on", "Equivocate, ON")]
cols_e = [("lost", "Rounds lost (of 199)", ".1f"),
          ("lost_missed", "  of which missed proposal (M)", ".1f"),
          ("inval", "Rounds with invalid proposal (I)", ".1f"),
          ("missed", "Rounds with missed proposal (M)", ".1f"),
          ("conflict_rounds", "Rounds with a conflicting voter (C)", ".1f"),
          ("ratio", "Committed ratio", ".3f"),
          ("fin", "Mean finality, node 19 (ms)", ".2f"),
          ("tps", "Mean per-block TPS, node 19", ".1f"),
          ("byzp", "Rounds with a Byzantine primary", ".1f"),
          ("mean_E", "Mean |E(r)|", ".2f"),
          ("honest_excl", "Honest node-rounds excluded", ".1f"),
          ("forks", "Forked heights", ".1f")]
print(f"\n## (e) Other attacker modes (K=50), seeds 1-{NS}, mean +/- sd\n")
print(table(cfg_e, cols_e, res))
for c, l in [("withhold_on", "Withhold"), ("equiv_on", "Equivocate")]:
    tot = Counter()
    for m in res[c]:
        tot.update(m["excl_ids"])
    print(f"\n- {l}, excluded node-rounds: " + ", ".join(
        f"node {k}: {v}" for k, v in sorted(tot.items(), key=lambda x: int(x[0]))))
d = [res["withhold_on"][i]["lost_missed"] - res["withhold_off"][i]["lost_missed"] for i in range(NS)]
se = st.stdev(d) / len(d) ** 0.5
print(f"- Withhold, paired ON - OFF missed-proposal losses: mean {st.mean(d):+.2f}, "
      f"95% CI approx [{st.mean(d) - 2.262 * se:+.2f}, {st.mean(d) + 2.262 * se:+.2f}]")
