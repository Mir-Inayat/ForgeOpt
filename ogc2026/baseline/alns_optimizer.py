import json
import time
import random
import math
from geometry_oracle import ShapeCacher
from sequence_packer import SequencePacker

# --- MOVE 2a: UCB1 Repair Bandit hard-gate ---
# Root cause of P3 killzone (EWMA Q-collapse). Disabled pending re-tune.
REPAIR_BANDIT_DISABLED = True
# --- END hard-gate constant ---

class ALNSOptimizer:
    def __init__(self,
                 prob_info,
                 use_legacy_selection=None,
                 use_legacy_repair_override=None,
                 bandit_asymmetric_prior=False,
                 bandit_legacy_repair_override_flag=False):
        self.prob_info = prob_info
        self.blocks = prob_info["blocks"]
        self.n_blocks = len(self.blocks)
        self.bays = prob_info["bays"]
        self.n_bays = len(self.bays)

        # --- MOVE 2a: Option 1 kwargs contract ---
        # Caller-authoritative. Fallback preserves legacy test harness behavior.
        if use_legacy_selection is not None:
            self.use_legacy_selection = bool(use_legacy_selection)
        else:
            # Legacy default: bandit ON
            self.use_legacy_selection = False

        if use_legacy_repair_override is not None:
            self.use_legacy_repair_override = bool(use_legacy_repair_override)
        else:
            # Legacy default with n>150 auto-flip (preserved for test harness compat ONLY)
            self.use_legacy_repair_override = True
            if self.n_blocks > 150:
                self.use_legacy_repair_override = False

        # Telemetry (mandatory)
        print(f"[V22a ALNS INIT] n_blocks={self.n_blocks} "
              f"use_legacy_selection={self.use_legacy_selection} "
              f"use_legacy_repair_override={self.use_legacy_repair_override}", flush=True)
        # --- END MOVE 2a resolution ---
        
        self.destroy_weights = [2.0, 1.0, 1.0, 1.0] # Favor worst-tardiness
        self.destroy_uses = [0, 0, 0, 0]
        self.destroy_scores = [0.0, 0.0, 0.0, 0.0]
        
        self.repair_weights = [1.0, 1.0] # 2 repair ops
        self.repair_uses = [0, 0]
        self.repair_scores = [0.0, 0.0]
        
        # === T3: UCB1 Bandit state ===
        from alns_bandit import UCB1Bandit
        self.bandit_lam: float = 0.05
        self.bandit_C: float = 1.0
        # Initialize Bandit selectors if not using legacy
        import random as _random
        self._bandit_rng = _random.Random()  # Uses global random.seed() state
        if not self.use_legacy_selection:
            self.destroy_bandit = UCB1Bandit(
                n_arms=len(self.destroy_weights),
                lam=self.bandit_lam,
                C=self.bandit_C,
                arm_names=[
                    "d_worst_tard",
                    "d_worst_bay",
                    "d_rand_slice",
                    "d_spatial_clust"
                ],
                rng=_random.Random(self._bandit_rng.random())
            )
            
            asym_blocks = self.n_blocks if bandit_asymmetric_prior else None
            self.repair_bandit = UCB1Bandit(
                n_arms=len(self.repair_weights),
                lam=self.bandit_lam,
                C=self.bandit_C,
                arm_names=[
                    "r_greedy",
                    "r_regret_2"
                ],
                rng=_random.Random(self._bandit_rng.random()),
                asymmetric_prior_n_blocks=asym_blocks
            )
        self.bandit_time_normalize: bool = False  # Default: raw reward (Option A/B)
        
        # Option C: for large problems, disable repair override and enable
        # time-normalized reward. This lets UCB1 make throughput-aware
        # decisions about Greedy vs Regret-2.
        if self.n_blocks > 150:
            self.bandit_time_normalize = True


        # Telemetry (opt-in)
        self.bandit_telemetry_path = None
        self._bandit_trace_fh = None
        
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
            
        # Bias toward tail: upper 60% of sequence
        min_start = max(0, len(seq) - n - int(len(seq) * 0.6))
        start_idx = random.randint(min_start, len(seq) - n)
        ripped_slice = seq[start_idx:start_idx+n]
        ripped_block_ids = [s[0] for s in ripped_slice]
        
        new_seq = seq[:start_idx] + seq[start_idx+n:]
        return new_seq, ripped_block_ids

    def destroy_spatial_cluster(self, seq, assigns, n=15):
        target_bay = random.randrange(self.n_bays)
        bay_width = self.bays[target_bay]["width"]
        bay_height = self.bays[target_bay]["height"]
        target_x = random.uniform(0, bay_width)
        target_y = random.uniform(0, bay_height)
        
        distances = []
        for a in assigns:
            if a["bay_id"] == target_bay:
                b_id = a["block_id"]
                dist = (a["x"] - target_x)**2 + (a["y"] - target_y)**2
                distances.append((b_id, dist))
                
        distances.sort(key=lambda x: x[1])
        ripped_block_ids = [x[0] for x in distances[:n]]
        
        if len(ripped_block_ids) < n:
            remaining = n - len(ripped_block_ids)
            for s in seq:
                if s[0] not in ripped_block_ids:
                    ripped_block_ids.append(s[0])
                    remaining -= 1
                    if remaining <= 0: break
                    
        new_seq = [s for s in seq if s[0] not in ripped_block_ids]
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

    def repair_regret_2_insertion(self, seq, ripped_blocks, cacher):
        new_seq = list(seq)
        local_packer = SequencePacker(self.prob_info, cacher)
        local_packer.evaluate_sequence(new_seq)
        
        b_targets = []
        for b_id in ripped_blocks:
            valid_orients = []
            for bay_id in range(self.n_bays):
                for oi in range(len(self.blocks[b_id]["shape"])):
                    shape = cacher.get_shape(b_id, oi)['bbox']
                    eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
                    eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
                    if eff_w <= self.bays[bay_id]["width"] + 1e-6 and eff_h <= self.bays[bay_id]["height"] + 1e-6:
                        valid_orients.append((bay_id, oi))
            if valid_orients:
                best_bay, best_orient = random.choice(valid_orients)
            else:
                best_bay, best_orient = 0, 0
                
            target_idx = 0
            my_due = self.blocks[b_id]["due_date"]
            for i, s in enumerate(new_seq):
                if self.blocks[s[0]]["due_date"] > my_due:
                    target_idx = i
                    break
            else:
                target_idx = len(new_seq)
                
            b_targets.append((b_id, best_bay, best_orient, target_idx))
            
        b_targets.sort(key=lambda x: x[3], reverse=True)
        
        regret_list = []
        for b_id, best_bay, best_orient, target_idx in b_targets:
            test_indices = [
                max(0, target_idx - 10),
                max(0, target_idx - 5),
                target_idx,
                min(len(new_seq), target_idx + 5),
                min(len(new_seq), target_idx + 10)
            ]
            test_indices = list(set(test_indices))
            test_indices.sort(reverse=True)
            
            costs = []
            for idx in test_indices:
                temp_seq = new_seq[:idx] + [(b_id, best_bay, best_orient)]
                score, _ = local_packer.evaluate_sequence(temp_seq)
                costs.append((score, idx, best_bay, best_orient))
                
            costs.sort(key=lambda x: x[0])
            if len(costs) >= 2:
                regret = costs[1][0] - costs[0][0]
            else:
                regret = 0
                
            regret_list.append((regret, b_id, costs[0][1], costs[0][2], costs[0][3]))
            
        regret_list.sort(key=lambda x: x[0], reverse=True)
        
        for reg, b_id, best_idx, best_bay, best_orient in regret_list:
            new_seq.insert(best_idx, (b_id, best_bay, best_orient))
            
        return new_seq

    def mutate_sequence(self, seq, assigns, cacher):
        # Scale destroy size: smaller for large problems = faster incremental eval
        if self.n_blocks <= 150:
            d_size = random.randint(8, 15)
        elif self.n_blocks <= 250:
            d_size = random.randint(5, 10)
        else:
            d_size = random.randint(3, 6)
            
        # === Destroy operator selection ===
        if self.use_legacy_selection:
            # ORIGINAL ROULETTE WHEEL
            d_tot = sum(self.destroy_weights)
            d_probs = [w / d_tot for w in self.destroy_weights]
            r = random.random()
            cum = 0.0
            d_op = 3
            for i, p in enumerate(d_probs):
                cum += p
                if r <= cum:
                    d_op = i
                    break
        else:
            d_op = self.destroy_bandit.select()
                
        # === Repair operator selection ===
        if REPAIR_BANDIT_DISABLED or self.use_legacy_repair_override or self.use_legacy_selection:
            if self.use_legacy_repair_override and self.n_blocks > 150:
                # Preserve current behavior on big problems
                r_op = 0
            else:
                # ORIGINAL ROULETTE WHEEL
                r_tot = sum(self.repair_weights)
                r_probs = [w / r_tot for w in self.repair_weights]
                r = random.random()
                cum = 0.0
                r_op = 1
                for i, p in enumerate(r_probs):
                    cum += p
                    if r <= cum:
                        r_op = i
                        break
        else:
            raise RuntimeError(
                "[V22a GUARD] UCB1 Repair Bandit invoked despite hard-gate. "
                "This path is unreachable under Move 2a policy. "
                f"n_blocks={self.n_blocks} REPAIR_BANDIT_DISABLED={REPAIR_BANDIT_DISABLED} "
                f"use_legacy_repair_override={self.use_legacy_repair_override}"
            )

        # Hard override for behemoth tracks to avoid O(N^4) geometric hang
        if self.n_blocks >= 250 and r_op == 1:
            r_op = 0
                
        if d_op == 0:
            new_seq, ripped = self.destroy_worst_tardiness(seq, assigns, n=d_size)
        elif d_op == 1:
            new_seq, ripped = self.destroy_worst_bay_imbalance(seq, assigns, n=d_size)
        elif d_op == 2:
            new_seq, ripped = self.destroy_random_slice(seq, n=d_size)
        else:
            new_seq, ripped = self.destroy_spatial_cluster(seq, assigns, n=d_size)
            
        if r_op == 0 or (self.use_legacy_repair_override and self.n_blocks > 150):
            final_seq = self.repair_greedy_insertion(new_seq, ripped, cacher)
        else:
            final_seq = self.repair_regret_2_insertion(new_seq, ripped, cacher)
            
        return final_seq, d_op, r_op

    def local_search_polish(self, seq, local_packer, soft_deadline):
        import time
        best_score, best_assigns = local_packer.evaluate_sequence(seq)
        best_seq = list(seq)
        
        start_idx = max(0, len(best_seq) - 30)
        indices = list(range(start_idx, len(best_seq) - 1))
        indices.sort(reverse=True)
        
        for i in indices:
            if time.monotonic() > soft_deadline:
                break
            if len(best_seq) < 2: break
            temp_seq = list(best_seq)
            temp_seq[i], temp_seq[i+1] = temp_seq[i+1], temp_seq[i]
            score, assigns = local_packer.evaluate_sequence(temp_seq, soft_deadline=soft_deadline)
            if score < best_score:
                best_score = score
                best_seq = list(temp_seq)
                best_assigns = assigns
                
        return best_score, best_seq, best_assigns

    def optimize(self, time_limit=290.0, initial_sequence=None):
        start_time = time.monotonic()
        soft_deadline = start_time + max(5.0, time_limit - 1.5)

        cacher = ShapeCacher(self.blocks)
        
        if initial_sequence is not None:
            current_seq = initial_sequence
        else:
            current_seq = self.generate_initial_sequence(cacher)
        
        local_packer = SequencePacker(self.prob_info, cacher)
        current_score, current_assigns = local_packer.evaluate_sequence(current_seq, soft_deadline=soft_deadline)
        
        # If initial evaluation timed out, bail immediately
        if current_score == float('inf'):
            return float('inf'), None
        
        best_seq = list(current_seq)
        best_score = current_score
        initial_score = current_score
        best_assigns = current_assigns
        
        T0 = 500000.0
        T_end = 1.0
        alpha = math.pow(T_end / T0, 1.0 / 2000.0) 
        T = T0
        
        iters = 0
        last_iter_time = 0.0
        
        while time.monotonic() - start_time < time_limit:
            elapsed = time.monotonic() - start_time
            if iters > 0 and (time_limit - elapsed) < last_iter_time * 1.5:
                break
                
            from solver_profiler import PROFILER
            PROFILER.inc_counter("alns_iterations")
            iter_start = time.monotonic()
            new_seq, d_op, r_op = self.mutate_sequence(current_seq, current_assigns, cacher)
            if new_seq is None:
                global n_null_mutations
                n_null_mutations += 1
                PROFILER.inc_counter("alns_null_moves")
                r_op_name = ["Greedy", "Regret-2", "Slack-Pack"][r_op]
                print(f"[ALNS NULL MUTATION] Operator {r_op_name} returned None.", flush=True)
                continue
            new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)
            last_iter_time = time.monotonic() - iter_start
            
            if iters == 1 and last_iter_time > 0:
                estimated_iters = max(5, int(time_limit / last_iter_time))
                alpha = math.pow(T_end / T0, 1.0 / estimated_iters)
            
            self.destroy_uses[d_op] += 1
            self.repair_uses[r_op] += 1
            op_key = f"d{d_op}_r{r_op}"
            if not hasattr(self, 'op_times'): self.op_times = {}
            if not hasattr(self, 'op_counts'): self.op_counts = {}
            self.op_times[op_key] = self.op_times.get(op_key, 0.0) + last_iter_time
            self.op_counts[op_key] = self.op_counts.get(op_key, 0) + 1
            
            if new_score < float('inf'):
                delta = new_score - current_score
                
                # Decide SA acceptance ONCE
                if delta < 0:
                    accepted = True
                else:
                    accepted = random.random() < math.exp(-delta / T)
                
                improved = new_score < best_score
                PROFILER.record_operator_usage(d_op, r_op, accepted, improved)
                    
                # Update legacy scores if needed
                if self.use_legacy_selection:
                    if delta < 0:
                        self.destroy_scores[d_op] += 1.5
                        self.repair_scores[r_op] += 1.5
                    elif accepted:
                        self.destroy_scores[d_op] += 0.5
                        self.repair_scores[r_op] += 0.5
                    else:
                        self.destroy_scores[d_op] -= 0.1
                        self.repair_scores[r_op] -= 0.1
                        
                    # Update legacy weights periodically
                    if iters % 10 == 0 and iters > 0:
                        for i in range(4):
                            if self.destroy_uses[i] > 0:
                                self.destroy_weights[i] = max(0.1, self.destroy_weights[i] * 0.9 + 0.1 * (self.destroy_scores[i] / self.destroy_uses[i]))
                        for i in range(2):
                            if self.repair_uses[i] > 0:
                                self.repair_weights[i] = max(0.1, self.repair_weights[i] * 0.9 + 0.1 * (self.repair_scores[i] / self.repair_uses[i]))
                else:
                    # === T3: Bandit reward ===
                    from alns_bandit import compute_reward
                    r = compute_reward(
                        prev_score=current_score,
                        new_score=new_score,
                        global_best=best_score,
                        accepted=accepted,
                        iter_seconds=last_iter_time,
                        time_normalize=self.bandit_time_normalize,
                    )
                    self.destroy_bandit.update(d_op, r)
                    self.repair_bandit.update(r_op, r)

                    # Telemetry
                    if self._bandit_trace_fh is not None:
                        import json
                        self._bandit_trace_fh.write(json.dumps({
                            "iter": iters,
                            "d_op": d_op, "r_op": r_op,
                            "delta": delta, "accepted": accepted,
                            "reward": r,
                            "iter_seconds": last_iter_time,
                            "current_score": current_score,
                            "new_score": new_score,
                            "best_score": best_score,
                            "T": T,
                            "repair_Q": list(self.repair_bandit.Q),
                        }) + "\n")
                
                if accepted:
                    PROFILER.inc_counter("alns_accepted_moves")
                    current_seq = new_seq
                    current_score = new_score
                    current_assigns = new_assigns
                    
                    if current_score < best_score:
                        PROFILER.inc_counter("alns_improving_moves")
                        best_score = current_score
                        best_seq = list(current_seq)
                        best_assigns = current_assigns
                        PROFILER.record_improvement(iters, best_score, time.monotonic() - start_time)
                        
                        # Local Search Polish on new best
                        pol_score, pol_seq, pol_assigns = self.local_search_polish(best_seq, local_packer, soft_deadline)
                        if pol_score < best_score:
                            best_score = pol_score
                            best_seq = pol_seq
                            best_assigns = pol_assigns
                            current_score = pol_score
                            current_seq = pol_seq
                            current_assigns = pol_assigns
                            PROFILER.record_improvement(iters, best_score, time.monotonic() - start_time)
                            
            T = max(T_end, T * alpha)
            iters += 1

            
        if self._bandit_trace_fh is not None:
            self._bandit_trace_fh.close()
            
        # Bandit final state (only if bandit was used)
        if not self.use_legacy_selection:
            print(f"BANDIT_DESTROY_Q: {self.destroy_bandit.Q}")
            print(f"BANDIT_DESTROY_N: {self.destroy_bandit.n}")
            print(f"BANDIT_REPAIR_Q: {self.repair_bandit.Q}")
            print(f"BANDIT_REPAIR_N: {self.repair_bandit.n}")
        else:
            print(f"LEGACY_DESTROY_USES: {self.destroy_uses}")
            print(f"LEGACY_REPAIR_USES: {self.repair_uses}")
            
        from solver_profiler import PROFILER
        acc = PROFILER.counters.get("alns_accepted_moves", 0)
        imp = PROFILER.counters.get("alns_improving_moves", 0)
        
        print(f"INITIAL_OBJ: {initial_score:.2f}")
        print(f"FINAL_OBJ: {best_score:.2f}")
        print(f"TOTAL_ITERS: {iters}")
        print(f"ACCEPTED: {acc} IMPROVING: {imp}")
        
        if hasattr(self, 'op_times'):
            for k, total_t in self.op_times.items():
                c = self.op_counts.get(k, 1)
                print(f"OP_TIME {k}: total={total_t:.2f}s count={c} avg={total_t/c:.3f}s")
                
        return best_score, best_assigns

if __name__ == '__main__':
    with open("../../train2/prob_36.json") as f:
        prob = json.load(f)
        
    optimizer = ALNSOptimizer(prob)
    t0 = time.monotonic()
    score, assigns = optimizer.optimize(time_limit=300.0) 
    t1 = time.monotonic()
    # print(f"Total optimization time: {t1-t0:.2f}s")
