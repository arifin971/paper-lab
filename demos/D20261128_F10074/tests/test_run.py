import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run

def test_small_hysteresis_shape_and_counts():
    T = 5
    process = [[0.0] * T for _ in range(run.N_AGENTS)]
    local = [[0.0] * T for _ in range(run.N_AGENTS)]
    measurement = [[0.0] * T for _ in range(run.N_AGENTS)]
    shock = [[0.0] * T for _ in range(run.N_AGENTS)]
    errors, messages = run.run_hysteresis(process, local, measurement, shock, high=0.5, low=0.03, budget=10, T=T)
    assert len(errors) == run.N_AGENTS
    assert len(errors[0]) == T
    assert all(m >= 0 for m in messages)

def test_small_fixed_shape_and_counts():
    T = 5
    process = [[0.0] * T for _ in range(run.N_AGENTS)]
    local = [[0.0] * T for _ in range(run.N_AGENTS)]
    measurement = [[0.0] * T for _ in range(run.N_AGENTS)]
    shock = [[0.0] * T for _ in range(run.N_AGENTS)]
    errors, messages = run.run_fixed(process, local, measurement, shock, budget=2, T=T)
    assert len(errors) == run.N_AGENTS
    assert len(errors[0]) == T
    assert all(m >= 0 for m in messages)
    assert sum(messages) == run.N_AGENTS * 2
