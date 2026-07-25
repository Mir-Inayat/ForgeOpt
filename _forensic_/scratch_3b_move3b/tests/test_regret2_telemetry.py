import os
import json
import subprocess
import pytest

def test_override_count_zero_on_small_problem():
    # Run P1 train instance (< 250 blocks) for 5s
    cmd = ["python", "main.py", "--problem", "../../train/prob_1.json", "--seed", "13", "--time-limit", "5", "--no-auto-dispatch"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0
    assert "REGRET2_OVERRIDE_TRIGGER_COUNT: 0" in res.stdout
    assert "REGRET2_OVERRIDE_TRIGGER_ITERS:" in res.stdout
    
    iters_line = [l for l in res.stdout.splitlines() if l.startswith("REGRET2_OVERRIDE_TRIGGER_ITERS:")][0]
    val = iters_line.split(":", 1)[1].strip()
    assert val == ""

def test_override_count_positive_on_behemoth():
    # Run P6 train instance (>= 250 blocks) for 120s with UCB1 (no auto dispatch, default uses UCB1)
    cmd = ["python", "main.py", "--problem", "../../train/prob_18.json", "--seed", "13", "--time-limit", "120", "--no-auto-dispatch", "--no-bandit-asymmetric-prior", "--no-legacy-repair-override"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0
    
    count_line = [l for l in res.stdout.splitlines() if l.startswith("REGRET2_OVERRIDE_TRIGGER_COUNT:")][0]
    count = int(count_line.split(":", 1)[1].strip())
    assert count > 0, res.stdout
    
    iters_line = [l for l in res.stdout.splitlines() if l.startswith("REGRET2_OVERRIDE_TRIGGER_ITERS:")][0]
    val = iters_line.split(":", 1)[1].strip()
    iters_list = [int(x) for x in val.split(",")]
    assert len(iters_list) == count

def test_override_semantics_unchanged():
    # Run P6 train instance for 5s with UCB1
    cmd = ["python", "main.py", "--problem", "../../train/prob_18.json", "--seed", "13", "--time-limit", "5", "--no-auto-dispatch"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    assert res.returncode == 0
    
    score = None
    for line in res.stdout.splitlines():
        if line.startswith("FINAL_SCORE:"):
            score = float(line.split(":", 1)[1].strip())
            
    # The pre-patch score on 5s is 150005617.0
    pre_patch_score = 150005617.0
    
    diff = abs(score - pre_patch_score) / pre_patch_score
    assert diff <= 0.0001, f"Score {score} deviated from pre-patch {pre_patch_score} by {diff*100}%"
