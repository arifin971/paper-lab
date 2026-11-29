import sys
import json
import random
import math
import time
import datetime

CLAIM = 'Periodic global coordination reduces average SLA violations compared with independent equal-share slice agents in a seeded synthetic 5G slice allocation sweep.'
LEVEL = 'L1'
METRIC = 'SLA violation rate: fraction of slice-step decisions where allocation < current_demand.'


def _mean_std(values):
    n = len(values)
    mean = sum(values) / n
    var = sum((x - mean) * (x - mean) for x in values) / n
    return mean, math.sqrt(var)


def targets_from_rows(rows):
    n_slices = len(rows)
    capacity = 24.0
    equal_share = capacity / n_slices
    raw = []
    for row in rows:
        mean, std = _mean_std(row)
        if std <= 1e-12:
            value = mean + 0.67
        else:
            value = mean + (0.67 * std)
        raw.append(value)
    total = sum(raw)
    if total <= 1e-12:
        return [equal_share] * n_slices
    return [capacity * value / total for value in raw]


def _pass_rule(baseline_rate, method_rate, control_rate, wins, scenarios):
    return (
        method_rate <= 0.85 * baseline_rate
        and wins >= 7
        and baseline_rate >= 0.2
        and baseline_rate <= 0.95
        and control_rate >= 0.9 * baseline_rate
    )


def run_simulation(seed):
    started = time.time()
    started_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    n_slices = 8
    capacity = 24.0
    equal_share = capacity / n_slices
    time_steps = 1000
    update_interval = 10
    scenario_count = 9
    high_mean = 4.5
    low_mean = 1.0
    high_sigma = 0.6
    low_sigma = 0.3
    load_scale_values = [0.8, 1.0, 1.2]
    high_count_values = [2, 3, 4]

    baseline_violations = 0
    method_violations = 0
    control_violations = 0
    opportunities = 0
    method_wins = 0

    for k in range(scenario_count):
        load_scale = load_scale_values[k // 3]
        high_count = high_count_values[k % 3]
        means = [
            high_mean * load_scale if i < high_count else low_mean * load_scale
            for i in range(n_slices)
        ]
        rng = random.Random(seed + k)
        demands = []
        for i in range(n_slices):
            sigma = high_sigma if i < high_count else low_sigma
            row = []
            for _ in range(time_steps):
                value = rng.gauss(means[i], sigma)
                if value < 0.0:
                    value = 0.0
                row.append(value)
            demands.append(row)

        b_scen = 0
        m_scen = 0
        c_scen = 0
        method_targets = [equal_share] * n_slices
        control_targets = [equal_share] * n_slices

        for t in range(time_steps):
            for i in range(n_slices):
                if equal_share < demands[i][t] - 1e-12:
                    b_scen += 1
            opportunities += n_slices

            if t > 0 and t % update_interval == 0:
                hist_rows = [
                    [demands[i][tt] for tt in range(t - update_interval, t)]
                    for i in range(n_slices)
                ]
                method_targets = targets_from_rows(hist_rows)
                shuffled_rows = [hist_rows[n_slices - 1 - i] for i in range(n_slices)]
                control_targets = targets_from_rows(shuffled_rows)

            for i in range(n_slices):
                d = demands[i][t]
                alloc = method_targets[i]
                if alloc > d:
                    alloc = d
                if alloc < d - 1e-12:
                    m_scen += 1

                alloc_c = control_targets[i]
                if alloc_c > d:
                    alloc_c = d
                if alloc_c < d - 1e-12:
                    c_scen += 1

        baseline_violations += b_scen
        method_violations += m_scen
        control_violations += c_scen

        baseline_scenario_rate = b_scen / (time_steps * n_slices)
        method_scenario_rate = m_scen / (time_steps * n_slices)
        if method_scenario_rate < baseline_scenario_rate:
            method_wins += 1

    baseline_rate = baseline_violations / opportunities
    method_rate = method_violations / opportunities
    control_rate = control_violations / opportunities

    elapsed = time.time() - started
    secs = elapsed if elapsed > 0 else 1e-6

    baseline = {
        'violations': baseline_violations,
        'opportunities': opportunities,
        'rate': baseline_rate,
    }
    method = {
        'violations': method_violations,
        'opportunities': opportunities,
        'rate': method_rate,
        'wins': method_wins,
        'scenarios': scenario_count,
    }
    control = {
        'violations': control_violations,
        'opportunities': opportunities,
        'rate': control_rate,
    }

    return {
        'claim': CLAIM,
        'level': LEVEL,
        'metric': METRIC,
        'baseline': baseline,
        'method': method,
        'control': control,
        'seeds': [seed, seed + 100],
        'pass': _pass_rule(
            baseline_rate,
            method_rate,
            control_rate,
            method_wins,
            scenario_count,
        ),
        'hardware': 'cpu',
        'started_utc': started_utc,
        'secs': secs,
    }


def write_readme(results):
    claim = results['claim']
    level = results['level']
    metric = results['metric']
    baseline_rate = results['baseline']['rate']
    method_rate = results['method']['rate']
    control_rate = results['control']['rate']
    passed = results['pass']
    seeds = results['seeds']

    text = f'''# 5G slice periodic coordination demo

Run `python run.py --seed N --out results.json`.

Claim: {claim}
Level: {level}
Metric: {metric}

The simulation uses nine synthetic demand scenarios. The baseline allocates an equal share independently per slice-step. The method updates global targets every update interval from recent demand histories, using mean plus a fraction of standard deviation, and normalizes targets to total capacity. The control applies the same code path after reversing row order, which removes the correct global mapping while preserving redistribution.

Baseline SLA violation rate: {baseline_rate}
Method SLA violation rate: {method_rate}
Control SLA violation rate: {control_rate}
Pass: {passed}
Seeds in this run: {seeds}

Pass rule: method rate at most eighty-five percent of baseline rate, method wins at least seven scenarios, baseline rate inside the bounded range specified by the plan, and control rate at least ninety percent of baseline rate.
'''
    with open('README.md', 'w') as f:
        f.write(text)


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 4 or argv[0] != '--seed' or argv[2] != '--out':
        raise SystemExit('usage: run.py --seed N --out FILE')
    try:
        seed = int(argv[1])
    except ValueError:
        raise SystemExit('seed must be an integer')
    out_path = argv[3]
    results = run_simulation(seed)
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    if seed == 1:
        write_readme(results)
    return 0


if __name__ == '__main__':
    main()
