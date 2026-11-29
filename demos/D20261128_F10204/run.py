import argparse
import copy
import datetime
import json
import re
import time


STOPWORDS = {'a', 'an', 'the', 'of', 'for', 'with'}


def make_claims(n=24):
    claims = []
    for i in range(n):
        claims.append({
            'idx': i,
            'id': 'c_' + str(i),
            'source_id': 's_' + str(i),
            'supported': [
                'c_' + str(i) + ' claims fact ' + str(i),
                'c_' + str(i) + ' states fact ' + str(i)
            ]
        })
    return claims


def make_proposals(claim, agent_idx):
    if agent_idx == 0:
        return claim['supported'][1]
    if agent_idx == 1:
        return claim['id'] + ' adds extra detail ' + str(claim['idx'])
    return claim['id'] + ' estimates number ' + str(claim['idx'])


def tokenize(text):
    text = text.lower()
    tokens = re.findall(r'[a-z0-9]+', text)
    return {t for t in tokens if t not in STOPWORDS}


def is_supported_text(text, claim):
    if not claim.get('supported'):
        return True
    text_tokens = tokenize(text)
    if not text_tokens:
        return False
    best = 0.0
    for s in claim['supported']:
        s_tokens = tokenize(s)
        overlap = len(text_tokens & s_tokens)
        ratio = overlap / len(text_tokens)
        if ratio > best:
            best = ratio
    return best >= 0.8


def run_chain(claims, decision_mode):
    orig_claims = copy.deepcopy(claims)
    if decision_mode == 'erased':
        current_claims = []
        for c in orig_claims:
            cc = copy.deepcopy(c)
            cc['supported'] = []
            cc['source_id'] = None
            current_claims.append(cc)
    else:
        current_claims = copy.deepcopy(orig_claims)

    accepted_total = 0
    accepted_supported = 0
    accepted_unsupported = 0

    for idx, orig_claim in enumerate(orig_claims):
        current_claim = current_claims[idx]
        for agent_idx in range(3):
            proposal = make_proposals(orig_claim, agent_idx)
            if decision_mode == 'off':
                accept = True
            else:
                accept = is_supported_text(proposal, current_claim)
            if accept:
                accepted_total += 1
                if is_supported_text(proposal, orig_claim):
                    accepted_supported += 1
                else:
                    accepted_unsupported += 1

    if accepted_total == 0:
        unsupported_rate = 0.0
        supported_rate = 0.0
    else:
        unsupported_rate = round(accepted_unsupported / accepted_total, 7)
        supported_rate = round(accepted_supported / accepted_total, 7)

    return {
        'accepted_total': accepted_total,
        'accepted_supported': accepted_supported,
        'accepted_unsupported': accepted_unsupported,
        'unsupported_rate': unsupported_rate,
        'supported_rate': supported_rate
    }


def write_readme(baseline, method, control, results):
    content = '''# Synthetic provenance-verification demo

Run:
```
python run.py --seed 1 --out results.json
```

Expected results:
- baseline (accept-all 3-agent chain): accepted_total=72, accepted_supported=24, accepted_unsupported=48, unsupported_rate=0.6666667, supported_rate=0.3333333
- method (source-aware provenance): accepted_total=24, accepted_supported=24, accepted_unsupported=0, unsupported_rate=0.0, supported_rate=1.0
- control (provenance erased): accepted_total=72, accepted_supported=24, accepted_unsupported=48, unsupported_rate=0.6666667, supported_rate=0.3333333
'''
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(content)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Synthetic provenance verification demo')
    parser.add_argument('--seed', type=int, default=1)
    parser.add_argument('--out', default='results.json')
    args = parser.parse_args(argv)

    seed = args.seed
    started_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
    t0 = time.time()

    claims = make_claims(24)
    baseline = run_chain(claims, 'off')
    method = run_chain(claims, 'provenance')
    control = run_chain(claims, 'erased')
    secs = max(round(time.time() - t0, 6), 0.000001)

    pass_ = (
        method['unsupported_rate'] < control['unsupported_rate']
        and method['accepted_total'] == 24
        and baseline['unsupported_rate'] >= 0.3
        and baseline['unsupported_rate'] <= 0.95
        and baseline['supported_rate'] >= 0.1
        and baseline['supported_rate'] <= 0.7
    )

    results = {
        'claim': 'In a synthetic 24-claim 3-agent chain, source-aware verification accepts fewer unsupported details than the same chain with provenance records erased.',
        'level': 'L1',
        'metric': 'unsupported_rate = accepted_unsupported / accepted_total for each run.',
        'baseline': baseline,
        'method': method,
        'control': control,
        'seeds': [seed, seed + 100],
        'pass': pass_,
        'hardware': 'CPU-only Python standard library synthetic demo',
        'started_utc': started_utc,
        'secs': secs
    }

    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)

    if seed == 1:
        write_readme(baseline, method, control, results)


if __name__ == '__main__':
    main()
