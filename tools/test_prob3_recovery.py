import json
import time
import sys
sys.path.insert(0, 'ogc2026/baseline')
import utils
import geometry_oracle
import hybrid_engine
from sequence_packer import SequencePacker
from myalgorithm import _solution_to_sequence, _build_operations
from island_optimizer import run_island_alns

with open('hidden_test/prob_3.json') as f:
    prob_info = json.load(f)

cacher = geometry_oracle.ShapeCacher(prob_info["blocks"])
packer = SequencePacker(prob_info, cacher)

# 1. Hybrid Engine
t0 = time.monotonic()
hybrid_sol = hybrid_engine.algorithm(prob_info, timelimit=25.0)
seq_hybrid = _solution_to_sequence(hybrid_sol)
score_h, assigns_h = packer.evaluate_sequence(seq_hybrid)
print(f"Hybrid Initial Sequence Score on SequencePacker: {score_h:.0f} (took {time.monotonic()-t0:.1f}s)")

# 2. Run Island ALNS starting from seq_hybrid for 120s
sol = run_island_alns(prob_info, seq_hybrid, time_limit=120.0, num_workers=6)
feas = utils.check_feasibility(prob_info, sol)
print(f"Island ALNS Result: Objective = {feas['objective']:.0f}, obj1 = {feas['obj1']}, obj2 = {feas['obj2']}, obj3 = {feas['obj3']}")
