import os
import sys
import json
import time
import subprocess
from shapely.geometry import Polygon

# Ensure we run in parity mode
os.environ["OGC_GEOMETRY_PARITY"] = "1"
os.environ["OGC_PARITY_DIAG_DIR"] = "diagnostics/z1_28_geometry_parity"

def run_synthetic_tests():
    print("--- Running Synthetic Geometry Tests ---")
    sys.path.insert(0, "C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline")
    import sequence_packer
    import geometry_oracle
    
    # We will just construct dummy problems
    prob = {
        "bays": [{"width": 100, "height": 100}],
        "blocks": []
    }
    
    # Helper to add a block shape
    def add_block(polys, is_rects=None, p_time=10):
        prob["blocks"].append({
            "block_id": len(prob["blocks"]),
            "shape": [{"layers": [list(p.exterior.coords)[:-1] for p in polys]}],
            "processing_time": p_time,
            "release_time": 0,
            "due_date": 100,
            "workload": 10.0,
            "bay_preferences": [1.0]
        })
        
    # synthetic polygon pairs:
    # 1. Touching bounds but disjoint actuals (L shapes)
    L1 = Polygon([(0,0), (10,0), (10,2), (2,2), (2,10), (0,10)])
    L2 = Polygon([(2,2), (10,2), (10,10), (8,10), (8,4), (2,4)])
    
    # 2. Nested bounding boxes without collision
    Outer = Polygon([(0,0), (10,0), (10,10), (0,10)], [[(2,2), (8,2), (8,8), (2,8)]])
    Inner = Polygon([(3,3), (7,3), (7,7), (3,7)])
    
    # 3. Touching corners
    R1 = Polygon([(0,0), (5,0), (5,5), (0,5)])
    R2 = Polygon([(5,5), (10,5), (10,10), (5,10)])
    
    # 4. Touching edges
    R3 = Polygon([(0,0), (5,0), (5,10), (0,10)])
    R4 = Polygon([(5,0), (10,0), (10,10), (5,10)])
    
    # 5. Overlapping edges (Area > 0 intersection)
    R5 = Polygon([(0,0), (6,0), (6,6), (0,6)])
    R6 = Polygon([(4,4), (10,4), (10,10), (4,10)])
    
    # 6. True identical footprints
    R7 = Polygon([(0,0), (5,0), (5,5), (0,5)])
    
    add_block([L1])
    add_block([L2])
    add_block([Outer])
    add_block([Inner])
    add_block([R1])
    add_block([R2])
    add_block([R3])
    add_block([R4])
    add_block([R5])
    add_block([R6])
    add_block([R7])
    add_block([R7])
    
    cacher = geometry_oracle.ShapeCacher(prob["blocks"])
    packer = sequence_packer.SequencePacker(prob, cacher)
    
    # Evaluate sequence to put them into the tree
    seq = []
    for i in range(len(prob["blocks"])):
        # We will manually place them and test them pairwise
        pass
        
    def test_pair(idx1, idx2, name):
        packer.bay_placed_blocks = [[]]
        packer.bay_trees = [None]
        
        # Place block 1 at (0,0) with time [0, 10]
        packer.evaluate_sequence([(idx1, 0, 0, 0, 0, 0)])
        
        # Now check conflicts for block 2 at (0,0) at r_time=0
        shape2 = cacher.get_shape(idx2, 0)
        # OGC_GEOMETRY_PARITY=1 is already set, so it will assert internally
        conflicts = packer._get_conflicts(0, 0, shape2, 0, 0)
        
        # Check temporal filtering (9. Pre-filtered via time)
        conflicts_temporal = packer._get_conflicts(0, 0, shape2, 0, 15) # r_time=15 > exit_t=10
        assert not conflicts_temporal, "Temporal filter failed"
        print(f"  [OK] {name}")
        
    test_pair(0, 1, "1. Touching bounds but disjoint actuals")
    test_pair(2, 3, "2. Nested bounding boxes without collision")
    test_pair(4, 5, "3. Touching corners")
    test_pair(6, 7, "4. Touching edges")
    test_pair(8, 9, "5. Overlapping (Area > 0 intersection)")
    test_pair(10, 11, "6. True identical footprints")
    test_pair(4, 6, "7. Pure rect vs. pure rect")
    test_pair(0, 4, "8. Complex polygon vs rect")

def run_integration_test():
    print("\n--- Running Integration Test with Parity Enabled ---")
    prob_path = "C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json"
    
    script = f"""
import sys
import json
import time
sys.path.insert(0, 'C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline')
import myalgorithm

with open('{prob_path}') as f:
    prob = json.load(f)

print("Starting solver for 15 seconds with OGC_GEOMETRY_PARITY=1")
sol = myalgorithm.algorithm(prob, timelimit=15)
print("Finished!")
"""
    env = os.environ.copy()
    env["OGC_GEOMETRY_PARITY"] = "1"
    
    proc = subprocess.run([sys.executable, "-c", script], env=env, capture_output=True, text=True)
    print(proc.stdout)
    if proc.stderr:
        print("STDERR:")
        print(proc.stderr)
        
    if proc.returncode != 0:
        print("INTEGRATION TEST FAILED.")
        sys.exit(1)

if __name__ == "__main__":
    run_synthetic_tests()
    run_integration_test()
    print("\nALL PARITY TESTS PASSED.")
