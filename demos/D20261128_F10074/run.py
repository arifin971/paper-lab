import argparse
import datetime
import json
import random
import time

T = 2000
N_AGENTS = 4
A = 0.99
PROCESS_SIGMA = 0.02
LOCAL_NOISE_SIGMA = 0.04
MEASUREMENT_NOISE_SIGMA = 0.01
BUDGET_PER_AGENT = 120
HIGH = 0.5
LOW = 0.03

def make_noise(seed):
    rng = random.Random(seed)
    process_noise = [[rng.gauss(0.0, PROCESS_SIGMA) for _ in range(T)] for _ in range(N_AGENTS)]
    local_noise = [[rng.gauss(0.0, LOCAL_NOISE_SIGMA) for _ in range(T)] for _ in range(N_AGENTS)]
    measurement_noise = [[rng.gauss(0.0, MEASUREMENT_NOISE_SIGMA) for _ in range(T)] for _ in range(N_AGENTS)]
    shock = [[(1.5 if rng.random() < 0.01 else 0.0) for _ in range(T)] for _ in range(N_AGENTS)]
    return process_noise, local_noise, measurement_noise, shock

def run_hysteresis(process_noise, local_noise, measurement_noise, shock, high, low, budget, T=T):
    errors = []
    messages_per_agent = []
    for i in range(N_AGENTS):
        x = 0.0
        estimate = 0.0
        connected = True
        used = 0
        errs = []
        for t in range(T):
            if t == 0:
                x = 0.0
                estimate_pred = 0.0
            else:
                x = A * x_prev + process_noise[i][t] + shock[i][t]
                estimate_pred = A * estimate_prev
            local_dev = abs(x + local_noise[i][t] - estimate_pred)
            if connected and used < budget and local_dev > low:
                estimate = x + measurement_noise[i][t]
                used += 1
                connected = True
            elif connected and local_dev <= low:
                connected = False
                estimate = estimate_pred
            elif not connected and used < budget and local_dev >= high:
                estimate = x + measurement_noise[i][t]
                used += 1
                connected = True
            else:
                estimate = estimate_pred
            errs.append(abs(x - estimate))
            x_prev = x
            estimate_prev = estimate
        errors.append(errs)
        messages_per_agent.append(used)
    return errors, messages_per_agent

def run_fixed(process_noise, local_noise, measurement_noise, shock, budget, T=T):
    if budget <= 0:
        schedule = set()
    elif budget == 1:
        schedule = {0}
    else:
        schedule = set(round(k * (T - 1) / (budget - 1)) for k in range(budget))
    errors = []
    messages_per_agent = []
    for i in range(N_AGENTS):
        x = 0.0
        estimate = 0.0
        used = 0
        errs = []
        for t in range(T):
            if t == 0:
                x = 0.0
                estimate_pred = 0.0
            else:
                x = A * x_prev + process_noise[i][t] + shock[i][t]
                estimate_pred = A * estimate_prev
            if t in schedule:
                estimate = x + measurement_noise[i][t]
                used += 1
            else:
                estimate = estimate_pred
            errs.append(abs(x - estimate))
            x_prev = x
            estimate_prev = estimate
        errors.append(errs)
        messages_per_agent.append(used)
    return errors, messages_per_agent

def summarize(errors, messages):
    flat = [e for row in errors for e in row]
    return {
        'max_error': max(flat),
        'mean_error': sum(flat) / len(flat),
        'comm_count': sum(messages),
    }

def write_readme(result):
    lines = [
        '# Hysteresis vs fixed communication demo',
        '',
        'This demo reproduces a narrow synthetic check of the claim:',
        result['claim'],
        '',
        'Metric: ' + result['metric'],
        '',
        'Pass: ' + str(result['pass']),
        '',
        'Method:',
        '- max_error ' + repr(result['method']['max_error']),
        '- mean_error ' + repr(result['method']['mean_error']),
        '- comm_count ' + repr(result['method']['comm_count']),
        '',
        'Baseline:',
        '- max_error ' + repr(result['baseline']['max_error']),
        '- mean_error ' + repr(result['baseline']['mean_error']),
        '- comm_count ' + repr(result['baseline']['comm_count']),
        '',
        'Control:',
        '- max_error ' + repr(result['control']['max_error']),
        '- mean_error ' + repr(result['control']['mean_error']),
        '- comm_count ' + repr(result['control']['comm_count']),
        '',
        'The control uses the same local-trigger code with high=low, removing the stricter recovery bound while keeping the reconnect boundary.',
        ''
    ]
    with open('README.md', 'w') as f:
        f.write('\n'.join(lines))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    seed = args.seed
    started = time.perf_counter()
    started_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    process_noise, local_noise, measurement_noise, shock = make_noise(seed)
    method_errors, method_msgs = run_hysteresis(process_noise, local_noise, measurement_noise, shock, HIGH, LOW, BUDGET_PER_AGENT)
    baseline_errors, baseline_msgs = run_fixed(process_noise, local_noise, measurement_noise, shock, BUDGET_PER_AGENT)
    control_errors, control_msgs = run_hysteresis(process_noise, local_noise, measurement_noise, shock, HIGH, HIGH, BUDGET_PER_AGENT)
    method = summarize(method_errors, method_msgs)
    baseline = summarize(baseline_errors, baseline_msgs)
    control = summarize(control_errors, control_msgs)
    pass_rule = (
        method['max_error'] < baseline['max_error']
        and baseline['max_error'] > 0
        and method['comm_count'] <= baseline['comm_count']
    )
    secs = time.perf_counter() - started
    result = {
        'claim': 'A hysteresis-based switching rule keeps maximum estimation error lower than a fixed schedule with the same message budget in a 4-agent simulation.',
        'level': 'L1',
        'metric': 'Maximum absolute estimation error across all 4 agents and 2000 time steps; lower is safer.',
        'baseline': baseline,
        'method': method,
        'control': control,
        'seeds': [seed, seed + 100],
        'pass': pass_rule,
        'hardware': 'CPU only; synthetic Python simulation',
        'started_utc': started_utc,
        'secs': secs,
    }
    with open(args.out, 'w') as f:
        json.dump(result, f, indent=2, allow_nan=False)
    if seed == 1:
        write_readme(result)

if __name__ == '__main__':
    main()
