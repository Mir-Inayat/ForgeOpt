import os
import sys
import json
import random
import pytest

# Add the baseline folder to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ogc2026', 'baseline'))

from utils import check_feasibility
from geometry_oracle import GeometryOracle, ShapeCacher

def load_prob(instance_num=1):
    path = os.path.join(os.path.dirname(__file__), '..', 'train', f'prob_{instance_num}.json')
    with open(path, 'r') as f:
        return json.load(f)

@pytest.fixture
def prob_info():
    return load_prob(1)

def test_oracle_strict_compliance(prob_info):
    """
    Test that GeometryOracle correctly finds non-overlapping, clearance-respecting,
    temporally valid slots by checking the resulting schedule against the strict
    evaluator (utils.check_feasibility).
    """
    random.seed(42)
    
    blocks = prob_info['blocks']
    bays = prob_info['bays']
    
    cacher = ShapeCacher(blocks)
    
    # We will instantiate one GeometryOracle per bay
    oracles = []
    for bay in bays:
        oracles.append(GeometryOracle(bay['width'], bay['height'], cacher))
        
    solution_operations = {}
    
    # Pick a random subset of blocks to place to avoid too long tests
    block_indices = list(range(min(20, len(blocks))))
    
    for b_idx in block_indices:
        b = blocks[b_idx]
        proc = b['processing_time']
        r_time = b['release_time']
        
        # Try to find a valid placement
        placed = False
        attempts = 0
        while not placed and attempts < 100:
            attempts += 1
            bay_id = random.randint(0, len(bays) - 1)
            oracle = oracles[bay_id]
            bay = bays[bay_id]
            
            orient_idx = random.randint(0, len(b['shape']) - 1)
            shape = cacher.get_shape(b_idx, orient_idx)
            
            # shape['bbox'] is (min_x, min_y, max_x, max_y)
            # we need x + max_x <= width, x + min_x >= 0
            min_x_off, min_y_off, max_x_off, max_y_off = shape['bbox']
            
            valid_x_min = int(max(0, -min_x_off))
            valid_x_max = int(bay['width'] - max_x_off)
            valid_y_min = int(max(0, -min_y_off))
            valid_y_max = int(bay['height'] - max_y_off)
            
            if valid_x_min > valid_x_max or valid_y_min > valid_y_max:
                continue # Shape doesn't fit in bay
                
            x = random.randint(valid_x_min, valid_x_max)
            y = random.randint(valid_y_min, valid_y_max)
            
            entry, exit_t = oracle.find_earliest_slot(b_idx, x, y, orient_idx, r_time, proc)
            
            if entry is not None:
                oracle.add_block(b_idx, x, y, orient_idx, entry, exit_t)
                
                # Add to solution dict
                entry_str = str(int(entry))
                exit_str = str(int(exit_t))
                
                if entry_str not in solution_operations:
                    solution_operations[entry_str] = []
                solution_operations[entry_str].append({
                    "type": "ENTRY",
                    "block_id": b_idx,
                    "bay_id": bay_id,
                    "x": x,
                    "y": y,
                    "orient_idx": orient_idx
                })
                
                if exit_str not in solution_operations:
                    solution_operations[exit_str] = []
                solution_operations[exit_str].append({
                    "type": "EXIT",
                    "block_id": b_idx,
                    "bay_id": bay_id
                })
                
                placed = True
                
        assert placed, f"Could not place block {b_idx} after 100 random attempts."
        
    # Sort the dictionary keys so check_feasibility Stage 1 doesn't fail due to iteration order
    sorted_operations = {}
    for k in sorted(solution_operations.keys(), key=int):
        # Within the same time step, EXIT must precede ENTRY
        ops = solution_operations[k]
        ops.sort(key=lambda op: 0 if op['type'] == 'EXIT' else 1)
        sorted_operations[k] = ops
        
    solution = {"operations": sorted_operations}
    
    # We must patch prob_info to only include the blocks we placed, 
    # since check_feasibility expects ALL blocks to be assigned.
    prob_info_subset = dict(prob_info)
    prob_info_subset['blocks'] = [blocks[i] for i in block_indices]
    # Update block IDs to match their index in the subset list, 
    # and update the solution accordingly.
    # Wait, check_feasibility checks block assignments using block_id.
    # If prob_info['blocks'] has length N, it expects block_ids 0 to N-1.
    # So we should just slice the first N blocks! Which we did (0 to 19).
    
    result = check_feasibility(prob_info_subset, solution)
    assert result["feasible"] is True, f"Feasibility check failed at stage {result['stage']}: {result['violations'][:5]}"

def test_spatial_conflicts_match_utils(prob_info):
    from utils import Bay, Block, check_collisions
    random.seed(123)
    
    blocks = prob_info['blocks']
    bays = prob_info['bays']
    cacher = ShapeCacher(blocks)
    
    for bay_id, bay_info in enumerate(bays):
        oracle = GeometryOracle(bay_info['width'], bay_info['height'], cacher)
        bay_obj = Bay.from_dict(bay_info, bay_id)
        
        placed_blocks_list = []
        for b_idx in range(5):
            b = blocks[b_idx]
            orient_idx = 0
            shape = cacher.get_shape(b_idx, orient_idx)
            # Find a valid x, y
            min_x_off, min_y_off, max_x_off, max_y_off = shape['bbox']
            x = int(max(0, -min_x_off)) + b_idx * 5
            y = int(max(0, -min_y_off)) + b_idx * 5
            
            # Place it
            oracle.add_block(b_idx, x, y, orient_idx, 0, 100)
            
            # Add to utils block list
            placed_blocks_list.append(Block(
                block_id=b_idx,
                block_data=b,
                x=x, y=y, orient_idx=orient_idx
            ))
            
        # Now try to place a 6th block and see if conflicts match
        b_idx = 5
        b = blocks[b_idx]
        orient_idx = 0
        shape = cacher.get_shape(b_idx, orient_idx)
        min_x_off, min_y_off, max_x_off, max_y_off = shape['bbox']
        test_x = int(max(0, -min_x_off))
        test_y = int(max(0, -min_y_off))
        
        # Oracle conflicts
        oracle_conflicts = oracle.get_spatial_conflicts(b_idx, test_x, test_y, orient_idx)
        if oracle_conflicts is None:
            continue # out of bounds
            
        # Extract overlapping layers
        oracle_overlap_pairs = set()
        for exist_b_idx, overlaps in oracle_conflicts.items():
            for k, j in overlaps:
                oracle_overlap_pairs.add((exist_b_idx, k, j))
                
        # Utils conflicts
        test_block = Block(
            block_id=b_idx,
            block_data=b,
            x=test_x, y=test_y, orient_idx=orient_idx
        )
        
        utils_results = check_collisions(bay_obj, placed_blocks_list + [test_block])
        
        utils_overlap_pairs = set()
        for res in utils_results:
            if res.block_a.block_id == b_idx:
                utils_overlap_pairs.add((res.block_b.block_id, res.layer_index, res.layer_index))
            elif res.block_b.block_id == b_idx:
                utils_overlap_pairs.add((res.block_a.block_id, res.layer_index, res.layer_index))
                
        # Filter oracle overlaps to only j == k since check_collisions only checks same layer
        oracle_same_layer = {(exist_idx, k, j) for exist_idx, k, j in oracle_overlap_pairs if k == j}
        
        assert oracle_same_layer == utils_overlap_pairs, "Oracle spatial conflicts do not match utils.check_collisions"

