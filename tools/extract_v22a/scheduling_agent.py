import math
from ortools.sat.python import cp_model

class SchedulingAgent:
    def __init__(self, prob_info, shape_cacher, safety_factor=0.70):
        self.prob_info = prob_info
        self.bays = prob_info['bays']
        self.blocks = prob_info['blocks']
        self.w1 = prob_info.get('weights', {}).get('w1', 1.0)
        self.w2 = prob_info.get('weights', {}).get('w2', 1.0)
        self.w3 = prob_info.get('weights', {}).get('w3', 1.0)
        self.safety_factor = safety_factor
        self.cacher = shape_cacher
        
        self.model = cp_model.CpModel()
        self.n_blocks = len(self.blocks)
        self.n_bays = len(self.bays)
        
        self._build_model()
        
    def _build_model(self):
        HORIZON = 50000  # large enough time horizon for these instances
        
        # 1. Bay capacities
        bay_capacities = []
        bay_areas = []
        for j in range(self.n_bays):
            area = self.bays[j]['width'] * self.bays[j]['height']
            bay_areas.append(area)
            cap = int(area * self.safety_factor)
            bay_capacities.append(cap)
            
        # 2. Block Areas (Max Bounding Box Area over all orientations)
        self.block_areas = []
        for i in range(self.n_blocks):
            max_area = 0
            for oi in range(len(self.blocks[i]['shape'])):
                shape = self.cacher.get_shape(i, oi)
                w = shape['bbox'][2] - shape['bbox'][0]
                h = shape['bbox'][3] - shape['bbox'][1]
                max_area = max(max_area, w * h)
            self.block_areas.append(int(math.ceil(max_area)))
            
        # 3. Variables
        self.assign_vars = {}
        self.start_vars = {}
        self.end_vars = {}
        self.tardiness_vars = {}
        
        for i in range(self.n_blocks):
            r_time = self.blocks[i]['release_time']
            p_time = self.blocks[i]['processing_time']
            d_time = self.blocks[i]['due_date']
            
            self.start_vars[i] = self.model.NewIntVar(r_time, HORIZON, f'start_{i}')
            self.end_vars[i] = self.model.NewIntVar(r_time + p_time, HORIZON + p_time, f'end_{i}')
            
            self.model.Add(self.end_vars[i] == self.start_vars[i] + p_time)
            
            self.tardiness_vars[i] = self.model.NewIntVar(0, HORIZON, f'tardiness_{i}')
            self.model.AddMaxEquality(self.tardiness_vars[i], [0, self.end_vars[i] - d_time])
            
            for j in range(self.n_bays):
                self.assign_vars[(i, j)] = self.model.NewBoolVar(f'assign_{i}_{j}')
                
            self.model.AddExactlyOne([self.assign_vars[(i, j)] for j in range(self.n_bays)])
            
        # 4. Cumulative constraints
        for j in range(self.n_bays):
            bay_intervals = []
            bay_demands = []
            for i in range(self.n_blocks):
                opt_interval = self.model.NewOptionalIntervalVar(
                    self.start_vars[i], 
                    self.blocks[i]['processing_time'], 
                    self.end_vars[i], 
                    self.assign_vars[(i, j)], 
                    f'opt_interval_{i}_{j}'
                )
                bay_intervals.append(opt_interval)
                bay_demands.append(self.block_areas[i])
            
            self.model.AddCumulative(bay_intervals, bay_demands, bay_capacities[j])
            
        # 5. Objectives
        z1 = sum(self.tardiness_vars[i] for i in range(self.n_blocks))
        
        penalties = []
        for i in range(self.n_blocks):
            prefs = self.blocks[i]['bay_preferences']
            s_max = max(prefs)
            for j in range(self.n_bays):
                penalties.append(self.assign_vars[(i, j)] * (s_max - prefs[j]))
        z3 = sum(penalties)
        
        # Z2 Workload imbalance
        avg_area = sum(bay_areas) / self.n_bays
        SCALE_FACTOR = 1000
        
        scaled_weighted_loads = []
        for j in range(self.n_bays):
            u_j = avg_area / bay_areas[j]
            load_j_expr = 0
            for i in range(self.n_blocks):
                # Apply the exact floating point ratio first before quantizing
                exact_contrib = self.blocks[i]['workload'] * u_j
                scaled_contrib = int(round(exact_contrib * SCALE_FACTOR))
                load_j_expr += self.assign_vars[(i, j)] * scaled_contrib
            scaled_weighted_loads.append(load_j_expr)
            
        z2_scaled = self.model.NewIntVar(0, 100000000, 'z2_scaled')
        for j in range(self.n_bays):
            for k in range(j + 1, self.n_bays):
                diff = self.model.NewIntVar(-100000000, 100000000, f'diff_{j}_{k}')
                self.model.Add(diff == scaled_weighted_loads[j] - scaled_weighted_loads[k])
                abs_diff = self.model.NewIntVar(0, 100000000, f'abs_diff_{j}_{k}')
                self.model.AddAbsEquality(abs_diff, diff)
                self.model.Add(z2_scaled >= abs_diff)
                
        w1_int = int(self.w1 * SCALE_FACTOR)
        w2_int = int(self.w2 * 1) # z2_scaled is already *SCALE_FACTOR
        w3_int = int(self.w3 * SCALE_FACTOR)
        
        self.model.Minimize(w1_int * z1 + w2_int * z2_scaled + w3_int * z3)
        
    def solve(self, time_limit_sec=10.0):
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit_sec
        solver.parameters.num_search_workers = 4
        # We can enable logging to see the solver progress
        # solver.parameters.log_search_progress = True
        
        status = solver.Solve(self.model)
        
        if status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            sequence = []
            for i in range(self.n_blocks):
                start_t = solver.Value(self.start_vars[i])
                bay = None
                for j in range(self.n_bays):
                    if solver.Value(self.assign_vars[(i, j)]) == 1:
                        bay = j
                        break
                sequence.append({
                    'block_id': i,
                    'bay_id': bay,
                    'start_time': start_t
                })
            sequence.sort(key=lambda x: (x['start_time'], x['block_id']))
            return sequence
        else:
            return None
