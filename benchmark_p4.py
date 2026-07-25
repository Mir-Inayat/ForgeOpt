import json
import time
import random
import psutil
import os
import sys

sys.path.append('ogc2026/baseline')
from sequence_packer import SequencePacker
from geometry_oracle import ShapeCacher

def run_benchmark():
    with open("train/prob_4.json", 'r') as f:
        prob = json.load(f)
    
    cacher = ShapeCacher(prob['blocks'])
    packer = SequencePacker(prob, cacher)
    
    seq = [(bid, prob["blocks"][bid]["bay_preferences"].index(max(prob["blocks"][bid]["bay_preferences"])), 0)
           for bid in range(len(prob["blocks"]))]
    
    rng = random.Random(42)
    mutations = []
    for _ in range(100):
        i, j = rng.sample(range(len(seq)), 2)
        mutations.append((i, j))
        
    print("Benchmarking Shapely...")
    current = seq[:]
    packer.evaluate_sequence(list(current)) # cold start
    t0 = time.time()
    for i, j in mutations:
        current[i], current[j] = current[j], current[i]
        packer.evaluate_sequence(list(current))
    shapely_time = time.time() - t0
    
    print("Benchmarking Skyline...")
    current = seq[:]
    packer.evaluate_sequence_skyline(list(current)) # cold start
    t0 = time.time()
    for i, j in mutations:
        current[i], current[j] = current[j], current[i]
        packer.evaluate_sequence_skyline(list(current))
    skyline_time = time.time() - t0
    
    process = psutil.Process(os.getpid())
    rss_mb = process.memory_info().rss / 1024 / 1024
    
    print(f"\nResults:")
    print(f"Shapely 100 swaps: {shapely_time:.2f}s")
    print(f"Skyline 100 swaps: {skyline_time:.2f}s")
    print(f"Speedup: {shapely_time / skyline_time:.2f}x")
    print(f"Peak RSS Memory: {rss_mb:.2f} MB")

if __name__ == "__main__":
    run_benchmark()
