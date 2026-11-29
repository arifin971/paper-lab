import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run


def test_simulate_metrics():
    res = run.simulate(1)
    assert 0.75 <= res['baseline']['in_acc'] <= 0.85
    assert 0.25 <= res['baseline']['shift_acc'] <= 0.35
    assert res['method']['shift_benefit'] > res['method']['in_benefit']
    assert res['pass'] is True
    assert res['secs'] > 0
    assert set(res.keys()) == {'claim', 'level', 'metric', 'baseline', 'method', 'control', 'seeds', 'pass', 'hardware', 'started_utc', 'secs'}


def test_select_uses_context_only_after_mismatch():
    cats = ['sports', 'politics', 'tech', 'health', 'arts']
    scores = [0.1, 0.9, 0.8, 0.7, 0.6]
    assert run.select(cats, scores, 'politics', False) == 1
    assert run.select(cats, scores, 'arts', False) == 2
    assert run.select(cats, scores, 'arts', True) == 4
