import json
import time
import random
import math
import multiprocessing
from geometry_oracle import ShapeCacher
from sequence_packer import SequencePacker

# Global packer instance for worker processes (to avoid pickling overhead and re-initialization)
_packer = None

def init_worker(prob_data):
    """Initializes the global sequence packer in each worker process."""
    global _packer
    cacher = ShapeCacher(prob_data["blocks"])
    _packer = SequencePacker(prob_data, cacher)

def evaluate_sequence_worker(sequence):
    """Worker function to evaluate a sequence using the global packer."""
    return _packer.evaluate_sequence(sequence)

class ALNSOptimizer:
    def __init__(self, prob_info):
        self.prob_info = prob_info
        self.blocks = prob_info["blocks"]
        self.n_blocks = len(self.blocks)
        self.bays = prob_info["bays"]
        self.n_bays = len(self.bays)
        
        self.operator_weights = [1.0, 1.0, 1.0]
        self.operator_uses = [0, 0, 0]
        self.operator_scores = [0.0, 0.0, 0.0]
        
    def generate_initial_sequence(self, cacher):
        """Generates an EDD-sorted initial sequence taking bay preferences into account."""
        blocks_with_id = [(i, b) for i, b in enumerate(self.blocks)]
        blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]["due_date"])
        seq = []
        for bi, b in blocks_sorted:
            prefs = b.get("bay_preferences", [0]*self.n_bays)
            bays_ordered = sorted(range(self.n_bays), key=lambda x: prefs[x], reverse=True)
            chosen_bay = bays_ordered[0]
            chosen_orient = 0
            found = False
            for bay_id in bays_ordered:
                for oi in range(len(b["shape"])):
                    shape = cacher.get_shape(bi, oi)['bbox']
                    eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                    eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                    if eff_w <= self.bays[bay_id]["width"] + 1e-6 and eff_h <= self.bays[bay_id]["height"] + 1e-6:
                        chosen_bay = bay_id
                        chosen_orient = oi
                        found = True
                        break
                if found:
                    break
            seq.append((bi, chosen_bay, chosen_orient))
        return seq

    def destroy_worst_tardiness(self, seq, assigns, n=10):
        tardiness_list = []
        for a in assigns:
            b_id = a["block_id"]
            due = self.blocks[b_id]["due_date"]
            tardy = max(0.0, a["exit_time"] - due)
            tardiness_list.append((b_id, tardy))
            
        tardiness_list.sort(key=lambda x: x[1], reverse=True)
        ripped_block_ids = [x[0] for x in tardiness_list[:n]]
        
        new_seq = [s for s in seq if s[0] not in ripped_block_ids]
        return new_seq, ripped_block_ids

    def destroy_worst_bay_imbalance(self, seq, assigns, n=10):
        bay_workloads = [0.0] * self.n_bays
        bay_blocks = [[] for _ in range(self.n_bays)]
        
        for a in assigns:
            b_id = a["block_id"]
            bay_id = a["bay_id"]
            workload = self.blocks[b_id]["workload"]
            bay_workloads[bay_id] += workload
            bay_blocks[bay_id].append(b_id)
            
        worst_bay = bay_workloads.index(max(bay_workloads))
        ripped_block_ids = random.sample(bay_blocks[worst_bay], min(n, len(bay_blocks[worst_bay])))
        
        new_seq = [s for s in seq if s[0] not in ripped_block_ids]
        return new_seq, ripped_block_ids

    def destroy_random_slice(self, seq, n=15):
        if len(seq) <= n:
            return [], [s[0] for s in seq]
            
        start_idx = random.randint(0, len(seq) - n)
        ripped_slice = seq[start_idx:start_idx+n]
        ripped_block_ids = [s[0] for s in ripped_slice]
        
        new_seq = seq[:start_idx] + seq[start_idx+n:]
        return new_seq, ripped_block_ids

    def repair_greedy_insertion(self, seq, ripped_blocks, cacher):
        new_seq = list(seq)
        for b_id in ripped_blocks:
            new_bay = random.randrange(self.n_bays)
            valid_orients = []
            for oi in range(len(self.blocks[b_id]["shape"])):
                shape = cacher.get_shape(b_id, oi)['bbox']
                eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                if eff_w <= self.bays[new_bay]["width"] + 1e-6 and eff_h <= self.bays[new_bay]["height"] + 1e-6:
                    valid_orients.append(oi)
                    
            if not valid_orients:
                new_orient = 0
                for bay_id in range(self.n_bays):
                    for oi in range(len(self.blocks[b_id]["shape"])):
                        shape = cacher.get_shape(b_id, oi)['bbox']
                        eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                        eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                        if eff_w <= self.bays[bay_id]["width"] + 1e-6 and eff_h <= self.bays[bay_id]["height"] + 1e-6:
                            new_bay = bay_id
                            new_orient = oi
                            break
            else:
                new_orient = random.choice(valid_orients)
                
            insert_idx = random.randint(0, len(new_seq))
            new_seq.insert(insert_idx, (b_id, new_bay, new_orient))
            
        return new_seq

    def mutate_sequence(self, seq, assigns, cacher):
        total_weight = sum(self.operator_weights)
        probs = [w / total_weight for w in self.operator_weights]
        r = random.random()
        cumulative = 0.0
        selected_op = 2
        for i, p in enumerate(probs):
            cumulative += p
            if r <= cumulative:
                selected_op = i
                break
                
        if selected_op == 0:
            new_seq, ripped = self.destroy_worst_tardiness(seq, assigns, n=10)
        elif selected_op == 1:
            new_seq, ripped = self.destroy_worst_bay_imbalance(seq, assigns, n=10)
        else:
            new_seq, ripped = self.destroy_random_slice(seq, n=15)
            
        final_seq = self.repair_greedy_insertion(new_seq, ripped, cacher)
        return final_seq, selected_op

    def optimize(self, time_limit=290.0):
        start_time = time.time()
        # print("Initializing cacher...", flush=True)
        cacher = ShapeCacher(self.blocks)
        # print("Generating initial sequence...", flush=True)
        current_seq = self.generate_initial_sequence(cacher)
        
        # print("Initializing local packer...", flush=True)
        local_packer = SequencePacker(self.prob_info, cacher)
        # print("Evaluating initial sequence...", flush=True)
        current_score, current_assigns = local_packer.evaluate_sequence(current_seq)
        
        best_seq = list(current_seq)
        best_score = current_score
        best_assigns = current_assigns
        # print(f"[{time.time()-start_time:.2f}s] Initial Score: {best_score}", flush=True)
        
        T0 = 500000.0
        T_end = 1.0
        alpha = math.pow(T_end / T0, 1.0 / 2000.0) 
        T = T0
        
        pool = multiprocessing.Pool(processes=4, initializer=init_worker, initargs=(self.prob_info,))
        
        iters = 0
        try:
            while time.time() - start_time < time_limit:
                batch = []
                ops_used = []
                for _ in range(4):
                    new_seq, op_idx = self.mutate_sequence(current_seq, current_assigns, cacher)
                    batch.append(new_seq)
                    ops_used.append(op_idx)
                
                results = pool.map(evaluate_sequence_worker, batch)
                
                best_batch_idx = -1
                best_batch_score = float('inf')
                for i, (score, _) in enumerate(results):
                    if score < best_batch_score:
                        best_batch_score = score
                        best_batch_idx = i
                        
                if best_batch_score < float('inf'):
                    delta = best_batch_score - current_score
                    op_used = ops_used[best_batch_idx]
                    self.operator_uses[op_used] += 1
                    
                    if delta < 0:
                        self.operator_scores[op_used] += 1.5
                    elif random.random() < math.exp(-delta / T):
                        self.operator_scores[op_used] += 0.5
                    else:
                        self.operator_scores[op_used] -= 0.1
                        
                    # Update weights periodically
                    if iters % 10 == 0 and iters > 0:
                        for i in range(3):
                            if self.operator_uses[i] > 0:
                                self.operator_weights[i] = max(0.1, self.operator_weights[i] * 0.9 + 0.1 * (self.operator_scores[i] / self.operator_uses[i]))
                    
                    if delta < 0 or random.random() < math.exp(-delta / T):
                        current_seq = batch[best_batch_idx]
                        current_score = best_batch_score
                        current_assigns = results[best_batch_idx][1]
                        
                        if current_score < best_score:
                            best_score = current_score
                            best_seq = list(current_seq)
                            best_assigns = current_assigns
                            # print(f"[{time.time()-start_time:.2f}s] New Best Score: {best_score}")
                            
                T = max(T_end, T * alpha)
                iters += 1
                
        finally:
            pool.terminate()
            pool.join()
            
        # print(f"ALNS completed {iters} iterations (Evaluated {iters * 4} sequences).")
        # print(f"Operator Weights: {self.operator_weights}")
        return best_score, best_assigns

if __name__ == '__main__':
    with open("../../train2/prob_36.json") as f:
        prob = json.load(f)
        
    optimizer = ALNSOptimizer(prob)
    t0 = time.time()
    score, assigns = optimizer.optimize(time_limit=300.0) 
    t1 = time.time()
    # print(f"Total optimization time: {t1-t0:.2f}s")
