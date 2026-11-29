import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run


def test_baseline():
    baseline = run.run_chain(run.make_claims(24), 'off')
    assert baseline['accepted_total'] == 72
    assert baseline['accepted_supported'] == 24
    assert baseline['accepted_unsupported'] == 48
    assert baseline['unsupported_rate'] == 0.6666667
    assert baseline['supported_rate'] == 0.3333333


def test_method():
    method = run.run_chain(run.make_claims(24), 'provenance')
    assert method['accepted_total'] == 24
    assert method['accepted_supported'] == 24
    assert method['accepted_unsupported'] == 0
    assert method['unsupported_rate'] == 0.0
    assert method['supported_rate'] == 1.0


def test_control():
    control = run.run_chain(run.make_claims(24), 'erased')
    assert control['accepted_total'] == 72
    assert control['accepted_supported'] == 24
    assert control['accepted_unsupported'] == 48
    assert control['unsupported_rate'] == 0.6666667
    assert control['supported_rate'] == 0.3333333
