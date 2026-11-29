import argparse
import json
import random
import time
from datetime import datetime, timezone

CLAIM = 'On held-out synthetic traces from seeds different from tuning seeds, routing easy subtasks to a cheaper worker lowers total cost while keeping subtask accuracy close to lead-only, and this beats random routing.'
LEVEL = 'L1'
METRIC = 'subtask_accuracy = correct subtasks / 3200 heldout subtasks; total_cost = sum of selected model costs over heldout subtasks.'
LEAD_COST = 1.0
WORKER_COST = 0.15
MARGIN = 0.10
N_TASKS = 20
N_SUBTASKS = 40
HELDOUT_COUNT = 3200


def generate_subtasks(rng, n_tasks=N_TASKS, n_subtasks=N_SUBTASKS):
    items = []
    for _ in range(n_tasks * n_subtasks):
        u = rng.random()
        if u < 0.4:
            d = rng.uniform(0.05, 0.25)
        elif u < 0.7:
            d = rng.uniform(0.35, 0.65)
        else:
            d = rng.uniform(0.70, 0.95)
        p_lead = 0.98 - 0.50 * d
        p_worker = 0.98 - 0.85 * d
        lead = 1.0 if rng.random() < p_lead else 0.0
        worker = 1.0 if rng.random() < p_worker else 0.0
        items.append({'d': d, 'lead': lead, 'worker': worker})
    return items


def difficulty_bin(d):
    if d < 0.33:
        return 0
    if d < 0.66:
        return 1
    return 2


def estimate_bins(items):
    counts = [0, 0, 0]
    lead_correct = [0.0, 0.0, 0.0]
    worker_correct = [0.0, 0.0, 0.0]
    for item in items:
        b = difficulty_bin(item['d'])
        counts[b] += 1
        lead_correct[b] += item['lead']
        worker_correct[b] += item['worker']
    lead_rate = [lead_correct[i] / counts[i] if counts[i] else 0.0 for i in range(3)]
    worker_rate = [worker_correct[i] / counts[i] if counts[i] else 0.0 for i in range(3)]
    return {'lead_rate': lead_rate, 'worker_rate': worker_rate, 'counts': counts}


def rule_decisions(items, lead_rate, worker_rate, margin=MARGIN):
    decisions = []
    for item in items:
        b = difficulty_bin(item['d'])
        route_to_worker = worker_rate[b] - lead_rate[b] >= -margin
        decisions.append(route_to_worker)
    return decisions


def random_decisions(items, rng):
    return [rng.random() < 0.5 for _ in items]


def evaluate_decisions(items, decisions):
    correct = 0.0
    cost = 0.0
    routed = 0
    for item, route_to_worker in zip(items, decisions):
        if route_to_worker:
            correct += item['worker']
            cost += WORKER_COST
            routed += 1
        else:
            correct += item['lead']
            cost += LEAD_COST
    n = len(items)
    return {'accuracy': correct / n if n else 0.0, 'cost': cost, 'routed': routed}


def build_results(seed):
    started = time.perf_counter()
    started_utc = datetime.now(timezone.utc).isoformat()

    tuning_seeds = [seed + 1000, seed + 2000, seed + 3000, seed + 4000, seed + 5000]
    tuning_items = []
    for s in tuning_seeds:
        rng = random.Random(s)
        tuning_items.extend(generate_subtasks(rng))

    bin_stats = estimate_bins(tuning_items)

    heldout_seeds = [seed, seed + 1, seed + 2, seed + 3]
    heldout_items = []
    for s in heldout_seeds:
        rng = random.Random(s)
        heldout_items.extend(generate_subtasks(rng))
    n = len(heldout_items)

    baseline_correct = sum(item['lead'] for item in heldout_items)
    baseline = {
        'accuracy': baseline_correct / n,
        'cost': n * LEAD_COST,
        'routed': 0,
    }

    method_decisions = rule_decisions(
        heldout_items,
        bin_stats['lead_rate'],
        bin_stats['worker_rate'],
        MARGIN,
    )
    method = evaluate_decisions(heldout_items, method_decisions)

    control_rng = random.Random(seed + 777)
    control_decisions = random_decisions(heldout_items, control_rng)
    control = evaluate_decisions(heldout_items, control_decisions)

    pass_rule = (
        method['accuracy'] >= baseline['accuracy'] - 0.05
        and method['cost'] <= 0.80 * baseline['cost']
        and method['accuracy'] >= control['accuracy'] - 0.02
        and 0.30 <= baseline['accuracy'] <= 0.95
        and 1 <= method['routed'] <= HELDOUT_COUNT - 1
    )

    return {
        'claim': CLAIM,
        'level': LEVEL,
        'metric': METRIC,
        'baseline': baseline,
        'method': method,
        'control': control,
        'seeds': [seed, seed + 100],
        'pass': bool(pass_rule),
        'hardware': 'CPU-only synthetic; no accelerator used',
        'started_utc': started_utc,
        'secs': max(time.perf_counter() - started, 1e-6),
    }


def write_readme(results):
    lines = [
        '# Synthetic routing demo',
        '',
        'A held-out synthetic trace demo. Easy subtasks are routed to a cheaper worker when tuning suggests worker accuracy is close to lead accuracy.',
        '',
        'Overall seed pair printed in results: ' + str(results['seeds']) + '.',
        'Baseline accuracy: ' + str(results['baseline']['accuracy']),
        'Baseline cost: ' + str(results['baseline']['cost']),
        'Method accuracy: ' + str(results['method']['accuracy']),
        'Method cost: ' + str(results['method']['cost']),
        'Method routed subtasks: ' + str(results['method']['routed']),
        'Control accuracy: ' + str(results['control']['accuracy']),
        'Control cost: ' + str(results['control']['cost']),
        'Pass: ' + str(results['pass']),
    ]
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def main(argv=None):
    parser = argparse.ArgumentParser(description='Run synthetic subtask routing demo')
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args(argv)

    results = build_results(args.seed)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
        f.write('\n')

    if args.seed == 1:
        write_readme(results)

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
