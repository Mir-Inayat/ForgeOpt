import math
import json
import time
import sys
import os

from ortools.sat.python import cp_model

# Add baseline dir to path so we can import geometry_oracle if needed
sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))
try:
    from geometry_oracle import ShapeCacher
except ImportError:
    # If run from within ogc2026/baseline
    from geometry_oracle import ShapeCacher

class BendersMaster:
    def __init__(self, prob_info):
        self.prob_info = prob_info
        self.blocks = prob_info["blocks"]
        self.bays = prob_info["bays"]
        self.num_blocks = len(self.blocks)
        self.num_bays = len(self.bays)
        
        self.w1 = prob_info.get("weights", {}).get("w1", 1.0)
        self.w2 = prob_info.get("weights", {}).get("w2", 1.0)
        self.w3 = prob_info.get("weights", {}).get("w3", 1.0)
        
        bay_areas = [b["width"] * b["height"] for b in self.bays]
        avg_area = sum(bay_areas) / self.num_bays if self.num_bays > 0 else 1
        self.u_factors = [avg_area / a for a in bay_areas]
        
        self.model = cp_model.CpModel()
        self.variables = {}
        
        self._init_variables()
        self._add_base_constraints()
        self._add_capacity_constraints()
        self._add_objective()

    def _init_variables(self):
        max_r_time = max(b["release_time"] for b in self.blocks) if self.num_blocks > 0 else 0
        sum_p_time = sum(b["processing_time"] for b in self.blocks)
        self.horizon = max_r_time + sum_p_time

        self.start_vars = []
        self.end_vars = []
        self.presence_vars = []
        self.bay_vars = []
        self.tardiness_vars = []
        
        for b in range(self.num_blocks):
            blk = self.blocks[b]
            
            start_var = self.model.NewIntVar(blk["release_time"], self.horizon, f'start_{b}')
            end_var = self.model.NewIntVar(blk["release_time"] + blk["processing_time"], self.horizon, f'end_{b}')
            self.start_vars.append(start_var)
            self.end_vars.append(end_var)
            
            bay_var = self.model.NewIntVar(0, self.num_bays - 1, f'bay_{b}')
            self.bay_vars.append(bay_var)
            
            b_presences = []
            for j in range(self.num_bays):
                p_var = self.model.NewBoolVar(f'presence_{b}_{j}')
                b_presences.append(p_var)
                self.model.Add(bay_var == j).OnlyEnforceIf(p_var)
                self.model.Add(bay_var != j).OnlyEnforceIf(p_var.Not())
            self.presence_vars.append(b_presences)
            
            self.model.AddExactlyOne(b_presences)
            
            tardiness = self.model.NewIntVar(0, self.horizon, f'tardiness_{b}')
            self.model.Add(tardiness >= end_var - blk["due_date"])
            self.tardiness_vars.append(tardiness)
            
        self.variables = {
            'start': self.start_vars,
            'end': self.end_vars,
            'presence': self.presence_vars,
            'bay': self.bay_vars
        }

    def _add_base_constraints(self):
        for b in range(self.num_blocks):
            blk = self.blocks[b]
            self.model.Add(self.end_vars[b] == self.start_vars[b] + blk["processing_time"])

    def _add_capacity_constraints(self):
        cacher = ShapeCacher(self.blocks)
        
        for j in range(self.num_bays):
            bay_area = self.bays[j]["width"] * self.bays[j]["height"]
            intervals = []
            demands = []
            for b in range(self.num_blocks):
                shape = cacher.get_shape(b, 0)['bbox']
                area = math.ceil(shape[2] - shape[0]) * math.ceil(shape[3] - shape[1])
                
                opt_interval = self.model.NewOptionalIntervalVar(
                    self.start_vars[b], 
                    self.blocks[b]["processing_time"], 
                    self.end_vars[b], 
                    self.presence_vars[b][j], 
                    f'opt_interval_{b}_{j}'
                )
                intervals.append(opt_interval)
                demands.append(int(area))
                
            self.model.AddCumulative(intervals, demands, int(bay_area))

    def _add_objective(self):
        z1_var = self.model.NewIntVar(0, self.horizon * self.num_blocks, 'z1')
        self.model.Add(z1_var == sum(self.tardiness_vars))
        
        z3_var = self.model.NewIntVar(0, 1000000, 'z3')
        pref_penalties = []
        for b in range(self.num_blocks):
            max_pref = max(self.blocks[b]["bay_preferences"])
            for j in range(self.num_bays):
                pref_penalties.append(self.presence_vars[b][j] * (max_pref - self.blocks[b]["bay_preferences"][j]))
        self.model.Add(z3_var == sum(pref_penalties))
        
        z2_var = self.model.NewIntVar(0, 10000000, 'z2')
        if self.num_bays >= 2:
            bay_loads = []
            for j in range(self.num_bays):
                u_scaled = int(self.u_factors[j] * 10000)
                load = self.model.NewIntVar(0, 1000000000, f'load_{j}')
                
                b_loads = []
                for b in range(self.num_blocks):
                    b_loads.append(self.presence_vars[b][j] * self.blocks[b]["workload"])
                
                self.model.Add(load == sum(b_loads) * u_scaled)
                bay_loads.append(load)
                
            for j1 in range(self.num_bays):
                for j2 in range(self.num_bays):
                    if j1 != j2:
                        diff = self.model.NewIntVar(-1000000000, 1000000000, f'diff_{j1}_{j2}')
                        self.model.Add(diff == bay_loads[j1] - bay_loads[j2])
                        
                        abs_diff = self.model.NewIntVar(0, 1000000000, f'abs_diff_{j1}_{j2}')
                        self.model.AddAbsEquality(abs_diff, diff)
                        
                        self.model.Add(z2_var * 10000 >= abs_diff)
        else:
            self.model.Add(z2_var == 0)
            
        max_w = max(self.w1, self.w2, self.w3)
        norm_w1 = max(1, int((self.w1 / max_w) * 100))
        norm_w2 = max(1, int((self.w2 / max_w) * 100))
        norm_w3 = max(1, int((self.w3 / max_w) * 100))
        
        self.model.Minimize(norm_w1 * z1_var + norm_w2 * z2_var + norm_w3 * z3_var)

    def solve(self, time_limit=10.0, previous_schedule=None):
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit
        solver.parameters.num_search_workers = 4
        solver.parameters.search_branching = cp_model.PORTFOLIO_SEARCH
        # solver.parameters.log_search_progress = True
                        
        status = solver.Solve(self.model)
        
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            schedule = []
            for b in range(self.num_blocks):
                bay = solver.Value(self.bay_vars[b])
                start = solver.Value(self.start_vars[b])
                schedule.append((b, bay, start))
            
            # Reconstruct the objective value using unscaled weights
            actual_obj = 0.0
            return status, solver.ObjectiveValue(), schedule
        else:
            return status, None, None

def add_benders_cut(model, variables, conflicting_block_ids, bay_id, day):
    start_vars = variables['start']
    end_vars = variables['end']
    presence_vars = variables['presence']
    
    conditions = []
    for b in conflicting_block_ids:
        # We need to enforce: start_vars[b] <= day < end_vars[b] AND presence_vars[b][bay_id]
        # Since end_vars[b] = start_vars[b] + processing_time, day < end_vars[b] is day - proc < start_vars[b]
        
        is_active = model.NewBoolVar(f'active_{b}_{day}')
        
        start_ok = model.NewBoolVar(f'start_ok_{b}_{day}')
        model.Add(start_vars[b] <= day).OnlyEnforceIf(start_ok)
        model.Add(start_vars[b] > day).OnlyEnforceIf(start_ok.Not())
        
        end_ok = model.NewBoolVar(f'end_ok_{b}_{day}')
        model.Add(end_vars[b] > day).OnlyEnforceIf(end_ok)
        model.Add(end_vars[b] <= day).OnlyEnforceIf(end_ok.Not())
        
        model.AddBoolAnd([start_ok, end_ok]).OnlyEnforceIf(is_active)
        model.AddBoolOr([start_ok.Not(), end_ok.Not()]).OnlyEnforceIf(is_active.Not())
        
        both_true = model.NewBoolVar(f'both_true_{b}_{bay_id}_{day}')
        model.AddBoolAnd([is_active, presence_vars[b][bay_id]]).OnlyEnforceIf(both_true)
        model.AddBoolOr([is_active.Not(), presence_vars[b][bay_id].Not()]).OnlyEnforceIf(both_true.Not())
        
        conditions.append(both_true)
        
    model.AddBoolOr([c.Not() for c in conditions])

if __name__ == '__main__':
    # Try resolving from correct paths
    if os.path.exists('train2/prob_21.json'):
        prob_path = 'train2/prob_21.json'
    else:
        prob_path = '../../train2/prob_21.json'
        
    with open(prob_path, 'r') as f:
        prob_info = json.load(f)
        
    print(f"Problem loaded: {prob_info['name']} ({len(prob_info['blocks'])} blocks, {len(prob_info['bays'])} bays)")
    
    master = BendersMaster(prob_info)
    print("Master model built. Solving...")
    t0 = time.time()
    status, obj, schedule = master.solve(time_limit=10.0)
    t1 = time.time()
    
    solver_status_name = cp_model.CpSolver().StatusName(status)
    print(f"Status: {solver_status_name}")
    print(f"Time: {t1-t0:.2f}s")
    if schedule:
        print(f"Objective (Scaled): {obj}")
        print(f"Sample schedule (first 5 blocks): {schedule[:5]}")
        
    print("\nTesting Benders cut addition...")
    if len(prob_info['blocks']) >= 3:
        # Mock cut
        add_benders_cut(master.model, master.variables, [0, 1, 2], 0, schedule[0][2] if schedule else 35)
        
    t2 = time.time()
    status2, obj2, sched2 = master.solve(time_limit=10.0)
    t3 = time.time()
    solver_status_name2 = cp_model.CpSolver().StatusName(status2)
    print(f"Status after cut: {solver_status_name2}")
    print(f"Time after cut: {t3-t2:.2f}s")
