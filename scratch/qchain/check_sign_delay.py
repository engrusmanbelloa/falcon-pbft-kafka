#!/usr/bin/env python3
"""Step 2: recover the sign delay each per-block CSV row was computed with.
tps = tx / max(finality + d, 0.001)  =>  d = tx/tps - finality.
Expected d = tx * 0.0002 s (Falcon) or tx * 0.00005 s (ECDSA); d = 0 means the
writing node had m_cryptoSignDelay == 0 (it had not yet been primary)."""
import csv, sys, glob, statistics as st
files = sys.argv[1:] or sorted(glob.glob("*.csv") + glob.glob("csv/*.csv") + glob.glob("csv_2/*.csv"))
print("| file | rows | rows d=0 | % | mean TPS as logged | mean TPS with d set correctly | change |")
print("|---|---|---|---|---|---|---|")
for f in files:
    # 12-col layout: tx=1, tps=7, finality=9; old 9-col layout: tx=1, tps=3, finality=5
    try: allr = [r for r in csv.reader(open(f))]
    except Exception: continue
    ncol = len(allr[0]) if allr else 0
    if ncol == 12: it, ip, ifn = 1, 7, 9
    elif ncol == 9: it, ip, ifn = 1, 3, 5
    else: continue
    rows = [r for r in allr if len(r) == ncol]
    if not rows: continue
    zero, logged, fixed = 0, [], []
    for r in rows:
        tx, tps, fin = float(r[it]), float(r[ip]), float(r[ifn])
        if tps <= 0: continue
        d = tx / tps - fin
        per = 0.0002 if abs(d - tx*0.0002) < abs(d - tx*0.00005) else 0.00005
        if abs(d) < 0.25 * tx * 0.00005: zero += 1
        logged.append(tps)
        # sign scheme cannot be recovered from a d=0 row; take it from the file's non-zero rows
        fixed.append((tx, fin, d))
    nz = [d/tx for tx, fin, d in fixed if abs(d) >= 0.25*tx*0.00005]
    per = st.median(nz) if nz else 0.0002
    per = 0.0002 if abs(per-0.0002) < abs(per-0.00005) else 0.00005
    corr = [tx / max(fin + tx*per, 0.001) for tx, fin, d in fixed]
    ml, mc = st.mean(logged), st.mean(corr)
    print(f"| {f} | {len(logged)} | {zero} | {100*zero/len(logged):.1f} | {ml:.2f} | {mc:.2f} | {100*(mc-ml)/ml:+.1f}% |")
