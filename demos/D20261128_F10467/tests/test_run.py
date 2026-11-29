import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run


def test_generate_data_counts():
    data = run.generate_data(1)
    assert len(data["entities"]) == 60
    assert len(data["propositions"]) == 180
    assert len(data["questions"]) == 200

    singles = [q for q in data["questions"] if q["type"] == "single"]
    multis = [q for q in data["questions"] if q["type"] == "multi"]
    assert len(singles) == 100
    assert len(multis) == 100


def test_retrieval_returns_three_in_order():
    data = run.generate_data(1)
    entity = data["entities"][0]
    props = run.retrieve(entity, data["propositions"], 3)
    assert len(props) == 3
    assert [p["attr"] for p in props] == ["alpha", "beta", "gamma"]


def test_metrics_pass_rule_seed_1():
    res = run.run_experiment(1)
    b = res["baseline"]
    m = res["method"]
    c = res["control"]

    assert res["pass"] is True
    assert m["acc_multi"] >= b["acc_multi"] + 0.15
    assert c["acc_multi"] <= b["acc_multi"] + 0.05
    assert 0.6 <= b["acc_single"] <= 0.98
    assert m["tokens"] == b["tokens"]


def test_results_shape_seed_2():
    res = run.run_experiment(2)
    expected = {
        "claim",
        "level",
        "metric",
        "baseline",
        "method",
        "control",
        "seeds",
        "pass",
        "hardware",
        "started_utc",
        "secs",
    }
    assert set(res.keys()) == expected
    assert res["seeds"] == [2, 102]
    assert res["pass"] is True
