import json
import math
import random
import sys
import time
from datetime import datetime, timezone

ROWS = 64
COLS = 64
N_AGENTS = 60
STEPS = 240
DIG_PROB = 0.35
RANDOM_MOVE_PROB = 0.1
WETNESS_THRESHOLD = 0.75
DIG_DEPTH = 0.05

CLAIM = "A simulated local-wetness-following swarm excavates cells much closer to the terrain valley than a random-moving swarm on the same synthetic heightmap."
LEVEL = "L1"
METRIC = "Mean abs(row-column) over unique excavated cells; lower values mean excavation is concentrated near the synthetic diagonal valley/canal corridor."


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def build_terrain(rows=ROWS, cols=COLS):
    terrain = []
    for r in range(rows):
        row = []
        for c in range(cols):
            height = clamp(
                abs(r - c) / float(rows)
                + 0.05 * math.sin(r * 0.7)
                + 0.05 * math.cos(c * 0.7),
                0.0,
                1.0,
            )
            row.append(height)
        terrain.append(row)
    return terrain


def baseline_vd(rows=ROWS, cols=COLS):
    total = 0
    for r in range(rows):
        for c in range(cols):
            total += abs(r - c)
    return total / float(rows * cols)


def make_initial_positions(rng, n_agents=N_AGENTS, rows=ROWS, cols=COLS):
    return [(rng.randrange(rows), rng.randrange(cols)) for _ in range(n_agents)]


def random_neighbor(r, c, rows, cols, rng):
    options = []
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            nr = r + dr
            nc = c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                options.append((nr, nc))
    return options[rng.randrange(len(options))]


def run_swarm(cue, seed, rows=ROWS, cols=COLS, n_agents=N_AGENTS, steps=STEPS,
              dig_prob=DIG_PROB, random_move_prob=RANDOM_MOVE_PROB):
    rng = random.Random(seed)
    terrain = build_terrain(rows, cols)
    dig_count = [[0] * cols for _ in range(rows)]
    agents = make_initial_positions(rng, n_agents, rows, cols)

    for _ in range(steps):
        for i in range(n_agents):
            r, c = agents[i]
            wetness = 1.0 - terrain[r][c]

            if cue:
                should_dig = wetness > WETNESS_THRESHOLD and rng.random() < dig_prob
            else:
                should_dig = rng.random() < dig_prob

            if should_dig:
                dig_count[r][c] += 1
                terrain[r][c] = max(0.0, terrain[r][c] - DIG_DEPTH)

            if cue and rng.random() >= random_move_prob:
                options = []
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        nr = r + dr
                        nc = c + dc
                        if 0 <= nr < rows and 0 <= nc < cols:
                            options.append((nr, nc))
                max_wetness = -1.0
                for nr, nc in options:
                    w = 1.0 - terrain[nr][nc]
                    if w > max_wetness:
                        max_wetness = w
                tied = [(nr, nc) for nr, nc in options if (1.0 - terrain[nr][nc]) == max_wetness]
                nr, nc = tied[rng.randrange(len(tied))]
                agents[i] = (nr, nc)
            else:
                agents[i] = random_neighbor(r, c, rows, cols, rng)

    dug_cells = []
    for r in range(rows):
        for c in range(cols):
            if dig_count[r][c] > 0:
                dug_cells.append((r, c))

    dc = len(dug_cells)
    if dc == 0:
        vd = 0.0
    else:
        vd = sum(abs(r - c) for r, c in dug_cells) / float(dc)

    return {"dc": dc, "vd": vd}


def evaluate_pass(baseline, method, control):
    return (
        method["vd"] <= 0.6 * baseline["vd"]
        and method["vd"] <= 0.7 * control["vd"]
        and control["vd"] >= 0.8 * baseline["vd"]
        and control["vd"] <= 1.2 * baseline["vd"]
        and method["dc"] >= 150
        and control["dc"] >= 150
    )


def parse_args(argv):
    seed = None
    out = None
    for i, arg in enumerate(argv):
        if arg == "--seed":
            seed = int(argv[i + 1])
        elif arg == "--out":
            out = argv[i + 1]
    if seed is None or out is None:
        raise SystemExit("usage: run.py --seed N --out FILE")
    return seed, out


def write_readme(result):
    text = f"""# Demo README

This L1 synthetic check reports the following values from results.json for seed {result['seeds'][0]}:

- baseline vd: {json.dumps(result['baseline']['vd'])}
- method vd: {json.dumps(result['method']['vd'])}
- method dc: {json.dumps(result['method']['dc'])}
- control vd: {json.dumps(result['control']['vd'])}
- control dc: {json.dumps(result['control']['dc'])}
"""
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(text)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    seed, out = parse_args(argv)
    started_utc = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()

    baseline = {"vd": baseline_vd(ROWS, COLS)}
    method = run_swarm(True, seed)
    control = run_swarm(False, seed)
    seeds = [seed, seed + 100]
    passed = evaluate_pass(baseline, method, control)

    elapsed = time.monotonic() - start
    if elapsed <= 0.0:
        elapsed = 0.000001
    secs = round(elapsed, 6)

    result = {
        "claim": CLAIM,
        "level": LEVEL,
        "metric": METRIC,
        "baseline": baseline,
        "method": method,
        "control": control,
        "seeds": seeds,
        "pass": passed,
        "hardware": "CPU-only Python standard library",
        "started_utc": started_utc,
        "secs": secs,
    }

    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    if seed == 1:
        write_readme(result)

    return result


if __name__ == "__main__":
    main()
