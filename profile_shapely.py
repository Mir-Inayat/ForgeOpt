import json
import time
import random
import cProfile
import pstats
import os
import sys

sys.path.append('ogc2026/baseline')
from sequence_packer import SequencePacker
from geometry_oracle import ShapeCacher

def run_benchmark():
    print("Loading problem 4...")
    with open("train/prob_4.json", 'r') as f:
        prob = json.load(f)
    
    cacher = ShapeCacher(prob['blocks'])
    packer = SequencePacker(prob, cacher)
    
    seq = [(bid, prob["blocks"][bid]["bay_preferences"].index(max(prob["blocks"][bid]["bay_preferences"])), 0)
           for bid in range(len(prob["blocks"]))]
    
    rng = random.Random(42)
    mutations = []
    for _ in range(10):
        i, j = rng.sample(range(len(seq)), 2)
        mutations.append((i, j))
        
    print("Cold start evaluation...")
    current = seq[:]
    packer.evaluate_sequence(list(current)) # cold start
    
    print("Profiling 100 incremental swaps...")
    def run_swaps():
        for i, j in mutations:
            current[i], current[j] = current[j], current[i]
            packer.evaluate_sequence(list(current))

    cProfile.runctx('run_swaps()', globals(), locals(), 'shapely_profile.stats')
    
    p = pstats.Stats('shapely_profile.stats')
    p.strip_dirs().sort_stats('cumtime').print_stats(15)

if __name__ == "__main__":
    run_benchmark()
