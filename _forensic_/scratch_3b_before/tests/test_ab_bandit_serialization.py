import json
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from benchmarks.ab_bandit import _stringify_tuple_keys

def test_stringify_tuple_keys_roundtrip():
    d = {("P4", "greedy"): {"mean": 30.8}, ("P4", "regret_2"): {"mean": 30.7}}
    result = _stringify_tuple_keys(d)
    assert "P4::greedy" in result
    assert "P4::regret_2" in result
    assert result["P4::greedy"]["mean"] == 30.8
    assert json.dumps(result)  # must not raise
