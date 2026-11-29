import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run


def test_run_simulation_contract():
    for seed in (1, 101):
        res = run.run_simulation(seed)
        baseline = res['baseline']
        method = res['method']
        control = res['control']
        assert 0.0 <= baseline['rate'] <= 1.0
        assert 0.0 <= method['rate'] <= 1.0
        assert 0.0 <= control['rate'] <= 1.0
        assert baseline['opportunities'] == method['opportunities'] == control['opportunities']
        assert 0 <= method['wins'] <= method['scenarios']
        assert method['scenarios'] == 9
        assert res['seeds'] == [seed, seed + 100]
        assert isinstance(res['pass'], bool)
        assert res['secs'] > 0
        assert len(res['started_utc']) > 0
