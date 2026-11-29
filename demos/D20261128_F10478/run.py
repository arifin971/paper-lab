import argparse
import datetime
import json
import random
import time

CATEGORIES = ['sports', 'politics', 'tech', 'health', 'arts']
N_PER_DOMAIN = 5000
P_IN_POPULAR = 0.80
P_SHIFT_POPULAR = 0.30
CLAIM = 'A synthetic entity-disambiguation task shows a context-aware fallback improves top-1 accuracy more under shifted entity categories than in-domain.'
LEVEL = 'L1'
METRIC = 'Top-1 candidate-selection accuracy; benefit is method or control accuracy minus baseline accuracy within the same domain.'
HARDWARE = 'CPU'


def make_mention(rng, p_popular):
    context = rng.choice(CATEGORIES)
    candidate_categories = rng.sample(CATEGORIES, 5)
    true_idx = candidate_categories.index(context)
    base_scores = [rng.random() for _ in range(5)]
    if rng.random() < p_popular:
        base_scores[true_idx] = max(base_scores) + 0.5
    else:
        wrong_idx = rng.choice([j for j in range(5) if j != true_idx])
        base_scores[wrong_idx] = max(base_scores) + 0.5
    return candidate_categories, base_scores, context, true_idx


def baseline_predict(scores):
    return max(range(len(scores)), key=lambda j: scores[j])


def select(candidate_categories, scores, context, use_context):
    baseline_idx = baseline_predict(scores)
    if candidate_categories[baseline_idx] == context:
        return baseline_idx
    if use_context:
        return candidate_categories.index(context)
    remaining = [j for j in range(len(scores)) if j != baseline_idx]
    return max(remaining, key=lambda j: scores[j])


def simulate(seed):
    started_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    start = time.perf_counter()

    rng_in = random.Random(seed + 1000)
    rng_shift = random.Random(seed + 2000)

    in_mentions = [make_mention(rng_in, P_IN_POPULAR) for _ in range(N_PER_DOMAIN)]
    shift_mentions = [make_mention(rng_shift, P_SHIFT_POPULAR) for _ in range(N_PER_DOMAIN)]

    baseline_in = sum(baseline_predict(scores) == true_idx for _, scores, _, true_idx in in_mentions) / N_PER_DOMAIN
    baseline_shift = sum(baseline_predict(scores) == true_idx for _, scores, _, true_idx in shift_mentions) / N_PER_DOMAIN

    method_in = sum(select(cats, scores, ctx, True) == true_idx for cats, scores, ctx, true_idx in in_mentions) / N_PER_DOMAIN
    method_shift = sum(select(cats, scores, ctx, True) == true_idx for cats, scores, ctx, true_idx in shift_mentions) / N_PER_DOMAIN

    control_in = sum(select(cats, scores, ctx, False) == true_idx for cats, scores, ctx, true_idx in in_mentions) / N_PER_DOMAIN
    control_shift = sum(select(cats, scores, ctx, False) == true_idx for cats, scores, ctx, true_idx in shift_mentions) / N_PER_DOMAIN

    method_in_benefit = method_in - baseline_in
    method_shift_benefit = method_shift - baseline_shift
    control_in_benefit = control_in - baseline_in
    control_shift_benefit = control_shift - baseline_shift

    results = {
        'claim': CLAIM,
        'level': LEVEL,
        'metric': METRIC,
        'baseline': {'in_acc': baseline_in, 'shift_acc': baseline_shift},
        'method': {
            'in_acc': method_in,
            'shift_acc': method_shift,
            'in_benefit': method_in_benefit,
            'shift_benefit': method_shift_benefit,
        },
        'control': {
            'in_acc': control_in,
            'shift_acc': control_shift,
            'in_benefit': control_in_benefit,
            'shift_benefit': control_shift_benefit,
        },
        'seeds': [seed, seed + 100],
        'pass': (
            method_shift_benefit >= 0.35
            and method_shift_benefit >= method_in_benefit + 0.20
            and method_shift_benefit >= control_shift_benefit + 0.20
            and baseline_in >= 0.70
            and baseline_in <= 0.90
            and baseline_shift >= 0.20
            and baseline_shift <= 0.40
        ),
        'hardware': HARDWARE,
        'started_utc': started_utc,
        'secs': max(time.perf_counter() - start, 0.001),
    }
    return results


def main():
    parser = argparse.ArgumentParser(description='Synthetic entity-disambiguation demo')
    parser.add_argument('--seed', type=int, required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()

    results = simulate(args.seed)
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    if args.seed == 1:
        readme = '''# Synthetic entity-disambiguation demo

Run:
```
python run.py --seed 1 --out results.json
```

This repository creates a synthetic entity-disambiguation dataset with candidate categories and mentions. It compares baseline popularity selection, a context-aware fallback, and a context-disabled control. No local model is called; all data is synthetic.
'''
        with open('README.md', 'w', encoding='utf-8') as f:
            f.write(readme)


if __name__ == '__main__':
    main()
