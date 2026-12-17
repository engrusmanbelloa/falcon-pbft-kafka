#!/usr/bin/env python3
"""Merge the receipt- and proposal-anchored outputs of analyze_round4.py.

usage: merge_round4.py receipt.md proposal.md merged.md

Both files have the same structure (same tables, same rows). For each table
row, cells that are equal are kept; cells that differ become
"R: <receipt value><br>P: <proposal value>". Non-table lines that differ
(e.g. the monotonicity statement) are both kept.
"""
import sys


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def main():
    r = open(sys.argv[1]).read().splitlines()
    p = open(sys.argv[2]).read().splitlines()
    assert len(r) == len(p), (len(r), len(p))
    out = []
    for a, b in zip(r, p):
        if a == b:
            out.append(a)
        elif a.startswith("|") and b.startswith("|") and len(cells(a)) == len(cells(b)):
            m = [x if x == y else f"R: {x}<br>P: {y}" for x, y in zip(cells(a), cells(b))]
            out.append("| " + " | ".join(m) + " |")
        else:
            out.extend([a, "", b])
    open(sys.argv[3], "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
