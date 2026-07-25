import sys
import os

alns_file = 'C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline/alns_optimizer.py'
v22_base = 'C:/Users/inayat/Desktop/HardestChallenge/tools/v26_base/alns_optimizer.py'
temp_ops = 'C:/Users/inayat/Desktop/HardestChallenge/temp_ops.py'

with open(v22_base, 'r', encoding='utf-8') as f:
    alns_content = f.read()

with open(temp_ops, 'r', encoding='utf-8') as f:
    ops_content = f.read()

# 1. Modify temp_ops content
ops_content = ops_content.replace('SLACK_OPS_MAX_N_BLOCKS = 250', 'SLACK_OPS_MAX_N_BLOCKS = 150\nSLACK_PACK_MAX_CANDIDATES_PER_BLOCK = 20\nn_candidates_accepted = 0\n')

delayed_placement_target = """            positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
            for cx, cy in positions:"""
delayed_placement_repl = """            positions = candidate_positions_fn(bay["width"], bay["height"], oracle.placed_blocks, bbox)
            if len(positions) > SLACK_PACK_MAX_CANDIDATES_PER_BLOCK:
                positions = sorted(positions, key=lambda p: p[0] + p[1])
                positions = positions[:SLACK_PACK_MAX_CANDIDATES_PER_BLOCK]
            for cx, cy in positions:"""
ops_content = ops_content.replace(delayed_placement_target, delayed_placement_repl)

graceful_target = """        if placement is None:
            return None
        bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)"""
graceful_repl = """        if placement is None:
            bay_id = 0
            cx, cy = 0, 0
            oi = 0
            entry_t = max(0.0, float(blocks[bid]["due_date"]) - float(blocks[bid]["processing_time"]))
            exit_t = entry_t + float(blocks[bid]["processing_time"])
        else:
            global n_candidates_accepted
            n_candidates_accepted += 1
            bay_id, cx, cy, oi, entry_t, exit_t = placement
        oracles[bay_id].add_block(bid, cx, cy, oi, entry_t, exit_t)"""
ops_content = ops_content.replace(graceful_target, graceful_repl)

# 2. Append to alns_optimizer
alns_content += "\n\n" + ops_content

# 3. Register operators in ALNSOptimizer.__init__
init_target_destroy = """        self.destroy_operators = [
            self.destroy_worst_tardiness,
            self.destroy_worst_bay_imbalance,
            self.destroy_random_slice,
            self.destroy_spatial_cluster
        ]"""
init_repl_destroy = """        self.destroy_operators = [
            self.destroy_worst_tardiness,
            self.destroy_worst_bay_imbalance,
            self.destroy_random_slice,
            self.destroy_spatial_cluster,
            alns_slack_shift_destroy
        ]"""
alns_content = alns_content.replace(init_target_destroy, init_repl_destroy)

init_target_repair = """        self.repair_operators = [
            self.repair_greedy_insertion,
            self.repair_regret_2_insertion
        ]"""
init_repl_repair = """        self.repair_operators = [
            self.repair_greedy_insertion,
            self.repair_regret_2_insertion,
            alns_slack_pack_repair
        ]"""
alns_content = alns_content.replace(init_target_repair, init_repl_repair)

# 4. Add safety guard in optimize() mutate loop
mutate_guard_target = """            iter_start = time.time()
            new_seq, d_op, r_op = self.mutate_sequence(current_seq, current_assigns, cacher)
            new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)"""
mutate_guard_repl = """            iter_start = time.time()
            new_seq, d_op, r_op = self.mutate_sequence(current_seq, current_assigns, cacher)
            if new_seq is None:
                continue
            new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)"""
alns_content = alns_content.replace(mutate_guard_target, mutate_guard_repl)

with open(alns_file, 'w', encoding='utf-8') as f:
    f.write(alns_content)
    
print("alns_optimizer.py rebuilt!")
