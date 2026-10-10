import copy
import random
from geometry_oracle import GeometryOracle
from prometheus_client import Gauge

SOLVER_ITERATION_COST = Gauge('solver_iteration_cost', 'Cost of the current ALNS iteration solution')
SOLVER_BEST_COST = Gauge('solver_best_cost', 'Best cost found so far by ALNS')

class WarmStartALNS:
    """
    Implements Architecture C: Warm-Start Reactive ALNS.
    Restricts the search space to the Blast Radius and heavily penalizes churn.
    """
    def __init__(self, bay_width, bay_height, shape_cacher, initial_schedule, blast_radius_calculator):
        self.bay_width = bay_width
        self.bay_height = bay_height
        self.shape_cacher = shape_cacher
        self.initial_schedule = initial_schedule
        self.blast_radius_calculator = blast_radius_calculator
        
    def repair_schedule(self, event, max_iterations=50, churn_penalty_weight=100.0):
        """
        Runs a micro-ALNS loop restricted only to the affected subset.
        """
        # 1. Calculate Blast Radius
        affected_ids, frozen_ids = self.blast_radius_calculator.calculate_blast_radius(event)
        
        # 2. Split schedule into frozen and affected
        frozen_blocks = [b for b in self.initial_schedule if b["block_id"] in frozen_ids]
        affected_blocks = [b for b in self.initial_schedule if b["block_id"] in affected_ids]
        
        # Handle Dynamic Injection (rush block)
        if event.get("event_type") == "DYNAMIC_INJECTION":
            rush_block = event.get("block", {})
            if rush_block:
                # Add to affected blocks to be scheduled
                affected_blocks.append({
                    "block_id": rush_block.get("block_id"),
                    "entry_time": rush_block.get("release_time"),
                    "exit_time": rush_block.get("due_date"),
                    "x": None, "y": None, "orient_idx": 0,
                    "is_rush": True
                })
            
        # Dictionary for original coordinate lookup to compute churn
        original_coords = {b["block_id"]: (b["x"], b["y"]) for b in self.initial_schedule if "x" in b and "y" in b}
        
        # 3. Freeze unaffected blocks as hard constraints
        oracle = GeometryOracle(self.bay_width, self.bay_height, self.shape_cacher)
        for b in frozen_blocks:
            oracle.add_block(b["block_id"], b["x"], b["y"], b["orient_idx"], b["entry_time"], b["exit_time"])
            
        base_snapshot = oracle.snapshot_state()
        
        # 4. ALNS Loop for affected blocks
        best_solution = None
        best_cost = float('inf')
        
        for _ in range(max_iterations):
            oracle.rollback_to_snapshot(base_snapshot)
            
            # Shuffle affected blocks (simulates destruction operator)
            current_affected = copy.deepcopy(affected_blocks)
            random.shuffle(current_affected)
            
            current_solution = []
            valid = True
            churn = 0.0
            
            for b in current_affected:
                placed = False
                
                # Try placing the block (simulates insertion operator)
                # We try the original position first to minimize churn, then random variations
                attempts = 20
                for i in range(attempts):
                    # Get available orientations
                    orients = list(self.shape_cacher.cache.get(b["block_id"], {0: None}).keys())
                    if not orients:
                        orients = [0]
                    cand_orient = random.choice(orients)
                    
                    if i == 0 and b["block_id"] in original_coords:
                        # Try exact original coordinates first to avoid churn
                        cand_x, cand_y = original_coords[b["block_id"]]
                    elif b["block_id"] in original_coords and random.random() < 0.5:
                        # Local search around original coordinates
                        ox, oy = original_coords[b["block_id"]]
                        cand_x = ox + random.uniform(-2, 2)
                        cand_y = oy + random.uniform(-2, 2)
                    else:
                        # Random placement
                        cand_x = random.uniform(0, self.bay_width)
                        cand_y = random.uniform(0, self.bay_height)
                        
                    conflicts = oracle.get_spatial_conflicts(b["block_id"], cand_x, cand_y, cand_orient)
                    
                    if conflicts is not None:
                        # Check kinematic overlap with spatially conflicting blocks
                        has_overlap = False
                        entry = b["entry_time"]
                        exit_t = b["exit_time"]
                        for c_idx, overlaps in conflicts.items():
                            cb = oracle.placed_blocks[c_idx]
                            E_a, E_e = cb["entry_time"], cb["exit_time"]
                            if E_a <= entry < E_e and any(j >= k for k, j in overlaps):
                                has_overlap = True; break
                            if E_a < exit_t <= E_e and any(j >= k for k, j in overlaps):
                                has_overlap = True; break
                            if entry <= E_a < exit_t and any(k >= j for k, j in overlaps):
                                has_overlap = True; break
                            if entry < E_e <= exit_t and any(k >= j for k, j in overlaps):
                                has_overlap = True; break
                            if max(entry, E_a) < min(exit_t, E_e) and any(j == k for k, j in overlaps):
                                has_overlap = True; break
                                
                        if not has_overlap:
                            oracle.add_block(b["block_id"], cand_x, cand_y, cand_orient, b["entry_time"], b["exit_time"])
                            placed = True
                            
                            # Heavily penalize coordinate changes
                            if b["block_id"] in original_coords:
                                ox, oy = original_coords[b["block_id"]]
                                dist = ((cand_x - ox)**2 + (cand_y - oy)**2)**0.5
                                churn += dist * churn_penalty_weight
                                
                            b["x"] = cand_x
                            b["y"] = cand_y
                            b["orient_idx"] = cand_orient
                            current_solution.append(b)
                            break
                            
                if not placed:
                    valid = False
                    break
                    
            if valid:
                SOLVER_ITERATION_COST.set(churn)
                if churn < best_cost:
                    best_cost = churn
                    best_solution = current_solution
                    SOLVER_BEST_COST.set(best_cost)
                    # If we achieved zero churn (perfect re-insertion without moving anything), we can stop early
                    if churn == 0.0:
                        break
                        
        return best_solution, best_cost
