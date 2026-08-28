import time
import json
import math
import numpy as np
import sys
sys.path.insert(0, 'ogc2026/baseline')
import geometry_oracle, sequence_packer, utils

with open('hidden_test/prob_3.json') as f:
    prob = json.load(f)

cacher = geometry_oracle.ShapeCacher(prob['blocks'])
packer = sequence_packer.SequencePacker(prob, cacher)

# Build dummy EDD sequence
blocks_with_id = [(i, b) for i, b in enumerate(prob['blocks'])]
blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]['due_date'])
seq = []
for bi, b in blocks_sorted:
    prefs = b.get('bay_preferences', [0]*len(prob['bays']))
    chosen_bay = max(range(len(prob['bays'])), key=lambda x: prefs[x])
    seq.append((bi, chosen_bay, 0))

# Benchmark current SequencePacker
t0 = time.perf_counter()
score1, assigns1 = packer.evaluate_sequence(seq)
t1 = time.perf_counter()
print(f"Current SequencePacker Time: {t1-t0:.4f}s, Score: {score1}")

# Mutated sequence (swap 2 blocks at index 50)
mutated_seq = list(seq)
mutated_seq[50], mutated_seq[51] = mutated_seq[51], mutated_seq[50]

t2 = time.perf_counter()
score2, assigns2 = packer.evaluate_sequence(mutated_seq)
t3 = time.perf_counter()
print(f"Current Fast-Forward Time (swap at 50): {t3-t2:.4f}s, Score: {score2}")
