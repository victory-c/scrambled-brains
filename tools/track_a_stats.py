#!/usr/bin/env python3
"""Track A of the preregistration (prereg-v1, sections 5 and 8) from fly-brain's result files: the 100 primary rides, the
medians, the bootstrap intervals, the held-out replays, the secondary design and predictions 1, 2, 3 and 5, as Markdown.

    python3 tools/track_a_stats.py [--fly ~/flybrain]

Reads fly_brain/results/rungs/**/cem.json, their heldout/*.json and JOBS.md (job ids). Needs numpy. Stops if a primary ride
is missing or has fewer than 60 generations.

Bootstrap (section 5): 10,000 replicates, numpy default_rng(0). Each replicate draws the 5 CEM seeds once, shared by all
rungs and speeds, and the 3 rewiring draws once per rung, shared by both speeds.
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np

SEEDS = range(211, 216)
SPEEDS = ("4.5", "4.0")
RUNGS = {"r0": [""], "r1": ["3", "4", "5"], "r2": ["3", "4", "5"], "r3": ["3", "4", "5"]}
CONDITIONS = ("gust301", "gust302", "vplus", "vminus")
MODEL = ("w0.9", "w1.1", "tmbr18", "tmbr22", "tau4.5", "tau5.5")


def pct(riders):
    """Share of the 48 riders in percent, halves rounded up."""
    return int(100 * riders / 48 + 0.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fly", default="~/flybrain")
    fly = Path(ap.parse_args().fly).expanduser()
    res = fly / "fly_brain/results/rungs"
    jobs = {}
    for line in open(fly / "JOBS.md"):
        m = re.match(r"\| (\d+) \|.*\| COMPLETED \|.*--job-name=(\S+)", line)
        if m:
            jobs[m[2]] = m[1]

    def ride(path):
        d = json.load(open(res / path / "cem.json"))
        h = d["history"]
        assert len(h) == 60, (path, len(h))
        return {"t": h[-1]["upright_mean"], "fin": round(48 * h[-1]["finish_frac"]), "last5": np.mean([x["upright_mean"] for x in h[-5:]]),
                "curve": [x["upright_mean"] for x in h], "lane": d["mu"][-1], "device": d["device"]}

    def replay(path, cond):
        return json.load(open(res / path / "heldout" / f"{cond}.json"))["outcome"]

    def path(r, d, v, s):
        return f"conf_{r}{'_s' + d if d else ''}/v{v}_s{s}"

    P = {(r, d, v, s): ride(path(r, d, v, s)) for r in RUNGS for d in RUNGS[r] for v in SPEEDS for s in SEEDS}
    assert len(P) == 100
    A = {(r, v): np.array([[P[r, d, v, s]["t"] for s in SEEDS] for d in RUNGS[r]]) for r in RUNGS for v in SPEEDS}
    med = {k: np.median(a) for k, a in A.items()}
    sd = {v: np.std(A["r0", v], ddof=1) for v in SPEEDS}

    rng = np.random.default_rng(0)
    boot = {(r, v): [] for r in ("r1", "r2", "r3") for v in SPEEDS}
    for _ in range(10000):
        si = rng.integers(0, 5, 5)
        di = {r: rng.integers(0, 3, 3) for r in ("r1", "r2", "r3")}
        for r, v in boot:
            boot[r, v].append(np.median(A[r, v][di[r]][:, si]) - np.median(A["r0", v][:, si]))

    print("### Riding time by cell\n\n| Speed (m/s) | Rung | Draw | " + " | ".join(f"Seed {s}" for s in SEEDS) + " | Median |\n|" + "---|" * 9)
    for v in SPEEDS:
        for r in RUNGS:
            for i, d in enumerate(RUNGS[r]):
                row = A[r, v][i]
                print(f"| {v} | {r.upper()} | {d or '—'} | " + " | ".join(f"{x:.2f}" for x in row) + f" | {np.median(row):.2f} |")

    print("\n### Primary outcome\n\n| Speed (m/s) | Rung | Rides | Median (s) | Range (s) | Minus R0 (s) | 95% interval (s) | Riders finishing, median | Generations to half of R0, median (range) |\n|" + "---|" * 9)
    for v in SPEEDS:
        for r in RUNGS:
            runs = [P[r, d, v, s] for d in RUNGS[r] for s in SEEDS]
            half = [next(g for g, x in enumerate(p["curve"]) if x >= med["r0", v] / 2) for p in runs]
            diff, ci = "—", "—"
            if r != "r0":
                lo, hi = np.percentile(boot[r, v], [2.5, 97.5])
                diff, ci = f"{med[r, v] - med['r0', v]:+.2f}", f"{lo:+.2f} to {hi:+.2f}"
            print(f"| {v} | {r.upper()} | {len(runs)} | {med[r, v]:.2f} | {A[r, v].min():.2f} to {A[r, v].max():.2f} | {diff} | {ci} | "
                  f"{pct(np.median([p['fin'] for p in runs]))}% | {np.median(half):.0f} ({min(half)} to {max(half)}) |")

    print("\n### Held-out replays by rung\n\n| Trained at (m/s) | Rung | Replays per condition | gust301 | gust302 | +0.5 m/s | −0.5 m/s |\n|" + "---|" * 7)
    for v in SPEEDS:
        for r in RUNGS:
            cells = []
            for c in CONDITIONS:
                o = [replay(path(r, d, v, s), c) for d in RUNGS[r] for s in SEEDS]
                n = sum(x["riders"] for x in o)
                pc = [100 * sum(x[k] for x in o) / n for k in ("finished", "left_road", "fell")]
                cells.append(f"{np.median([x['upright_mean'] for x in o]):.2f} ({pc[0]:.0f} / {pc[1]:.0f} / {pc[2]:.0f}%)")
            print(f"| {v} | {r.upper()} | {len(o)} | " + " | ".join(cells) + " |")

    print("\n### Secondary design\n\n| Ride | Seed | Job | Riding time (s) | Riders finishing |\n|" + "---|" * 5)
    sec = [("R0 top-32", "r0/top32_lane12", "4.5", s, f"sc-r0-top32_lane12-v4.5-s{s}") for s in SEEDS]
    sec += [(f"{r.upper()} draw {d} top-32", f"{r}_s{d}/top32_lane12", "4.5", 211, f"sc-{r}_s{d}-top32_lane12-v4.5-s211") for r in ("r1", "r2", "r3") for d in "345"]
    sec += [("R4 at 1.2 top-32", "r4_s1_w1.2/top32_lane12", "4.5", 211, "sc-r4_s1_w1.2-top32_lane12-v4.5-s211")]
    sec += [(f"R0 random-32, `READOUT_SEED` {k}", f"r0/rand32_r{k}_lane12", "4.5", 211, f"sc-r0-rand32_r{k}_lane12-v4.5-s211") for k in range(3)]
    sec += [(f"R0 bypass, {v} m/s", "r0/bypass", v, 211, f"sc-r0-bypass-v{v}-s211") for v in SPEEDS]
    sec += [(f"R0 model-side {m}", f"conf_model_{m}", "4.5", s, f"sc-model_{m}-v4.5-s{s}") for m in MODEL for s in (211, 212, 213)]
    T = {}
    for name, tag, v, s, job in sec:
        p = ride(f"{tag}/v{v}_s{s}")
        T.setdefault(name, []).append(p["t"])
        print(f"| {name} | {s} | {jobs[job]} | {p['t']:.2f} | {pct(p['fin'])}% |")
    print("\nMedians: " + ", ".join(f"{k} {np.median(x):.2f}" for k, x in T.items() if len(x) > 1))

    print("\n### Predictions\n")
    for v in SPEEDS:
        for r in ("r1", "r2"):
            gap = abs(med[r, v] - med["r0", v])
            print(f"P1 {r.upper()} {v}: |{med[r, v]:.3f} - {med['r0', v]:.3f}| = {gap:.3f}, SD {sd[v]:.3f}: {'holds' if gap <= sd[v] else 'fails'}")
        print(f"P2 R3 {v}: loss {100 * (1 - med['r3', v] / med['r0', v]):.1f}%: {'holds' if 1 - med['r3', v] / med['r0', v] < 0.3 else 'fails'}")
    r35, r4 = (ride(f"conf_{x}_cpu/v4.5_s211")["t"] for x in ("r35_s1_w0.47", "r4_s1_w1.2"))
    print(f"P2 R3.5: {r35:.2f} s, {100 * r35 / med['r0', '4.5']:.0f}% of R0, bound {0.7 * med['r0', '4.5']:.2f}: {'holds' if r35 < 0.7 * med['r0', '4.5'] else 'fails'}")
    a = replay("r4_s1_w1.2/top32_lane12/v4.5_s211", "seed201")
    b = [replay(f"r0/rand32_r{k}_lane12/v4.5_s211", "seed201")["upright_mean"] for k in range(3)]
    print(f"P3: R4 {a['upright_mean']:.2f} s, random-32 {[round(x, 2) for x in b]}, median {np.median(b):.2f}: {'holds' if a['upright_mean'] <= np.median(b) else 'fails'}")
    print(f"P5: R4 {r4:.2f} s, bound {med['r0', '4.5'] - sd['4.5']:.2f}: condition {'met' if r4 >= med['r0', '4.5'] - sd['4.5'] else 'not met'}")

    print("\n### Every primary ride\n\n| Speed (m/s) | Seed | Rung | Draw | Job | Riding time (s) | Finished | Last five gen. (s) | Lane-filter gain | gust301 | gust302 | +0.5 m/s | −0.5 m/s |\n|" + "---|" * 13)
    for v in SPEEDS:
        for s in SEEDS:
            for r in RUNGS:
                for d in RUNGS[r]:
                    p, name = P[r, d, v, s], f"cm-{r}{'_s' + d if d else ''}-v{v}-s{s}"
                    o = [replay(path(r, d, v, s), c) for c in CONDITIONS]
                    print(f"| {v} | {s} | {r.upper()} | {d or '—'} | {jobs[name]} | {p['t']:.2f} | {pct(p['fin'])}% | {p['last5']:.2f} | {p['lane']:+.2f} | "
                          + " | ".join(f"{x['upright_mean']:.2f} ({x['finished']})" for x in o) + " |")


if __name__ == "__main__":
    main()
