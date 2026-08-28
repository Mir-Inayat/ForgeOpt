import json
import time
import random
import math
from geometry_oracle import ShapeCacher
from sequence_packer import SequencePacker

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

        self.w1 = float(prob_info.get("weights", {}).get("w1", 1.0))
        self.w2 = float(prob_info.get("weights", {}).get("w2", 1.0))
        self.w3 = float(prob_info.get("weights", {}).get("w3", 1.0))

        # Operators: 5 Destroy, 3 Repair, 2 Local Search Mutators
        self.destroy_names = [
            "d_worst_tard", "d_bottleneck_window", "d_bay_imbalance", "d_random", "d_adjacent_window"
        ]
        self.destroy_weights = [3.5, 2.5, 1.5, 1.0, 2.0]
        self.destroy_uses = [0] * len(self.destroy_names)

        self.repair_names = ["r_edd_chronological", "r_best_bay", "r_slack_order"]
        self.repair_weights = [3.5, 2.0, 2.0]
        self.repair_uses = [0] * len(self.repair_names)

        # Bandit state
        from alns_bandit import UCB1Bandit
        self.destroy_bandit = UCB1Bandit(
            n_arms=len(self.destroy_weights),
            lam=0.05,
            C=1.0,
            arm_names=self.destroy_names,
            rng=random.Random(42)
        )
        self.repair_bandit = UCB1Bandit(
            n_arms=len(self.repair_weights),
            lam=0.05,
            C=1.0,
            arm_names=self.repair_names,
            rng=random.Random(43)
        )
        self.bandit_time_normalize = False

    def generate_initial_sequence(self, cacher):
        """Generates an EDD-sorted initial sequence taking bay preferences into account."""
        blocks_with_id = [(i, b) for i, b in enumerate(self.blocks)]
        blocks_sorted = sorted(blocks_with_id, key=lambda x: (x[1]["due_date"], x[1].get("release_time", 0)))
        seq = []
        for bi, b in blocks_sorted:
            prefs = b.get("bay_preferences", [0] * self.n_bays)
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

    # =========================================================================
    # DESTROY OPERATORS
    # =========================================================================

    def destroy_worst_tardiness(self, seq, assigns, n=10):
        if not assigns:
            return self.destroy_random(seq, n)

        tardiness_list = []
        for a in assigns:
            b_id = a["block_id"]
            due = self.blocks[b_id]["due_date"]
            tardy = max(0.0, a["exit_time"] - due)
            tardiness_list.append((b_id, tardy))

        tardiness_list.sort(key=lambda x: x[1], reverse=True)
        ripped = [x[0] for x in tardiness_list if x[1] > 0][:n]
        if len(ripped) < n:
            remaining = [x[0] for x in tardiness_list if x[0] not in ripped]
            ripped.extend(remaining[:n - len(ripped)])

        new_seq = [s for s in seq if s[0] not in ripped]
        return new_seq, ripped

    def destroy_bottleneck_window(self, seq, assigns, n=10):
        if not assigns:
            return self.destroy_random(seq, n)

        max_tardy = -1
        worst_block_assign = None
        for a in assigns:
            b_id = a["block_id"]
            tardy = a["exit_time"] - self.blocks[b_id]["due_date"]
            if tardy > max_tardy:
                max_tardy = tardy
                worst_block_assign = a

        if worst_block_assign is None or max_tardy <= 0:
            return self.destroy_random(seq, n)

        target_bay = worst_block_assign["bay_id"]
        target_entry = worst_block_assign["entry_time"]

        window_blocks = []
        for a in assigns:
            if a["bay_id"] == target_bay and abs(a["entry_time"] - target_entry) <= 35:
                window_blocks.append(a["block_id"])

        if len(window_blocks) > n:
            ripped = random.sample(window_blocks, n)
        else:
            ripped = list(window_blocks)
            remaining = [s[0] for s in seq if s[0] not in ripped]
            ripped.extend(random.sample(remaining, min(n - len(ripped), len(remaining))))

        new_seq = [s for s in seq if s[0] not in ripped]
        return new_seq, ripped

    def destroy_bay_imbalance(self, seq, assigns, n=10):
        if not assigns:
            return self.destroy_random(seq, n)

        bay_workloads = [0.0] * self.n_bays
        bay_blocks = [[] for _ in range(self.n_bays)]

        for a in assigns:
            b_id = a["block_id"]
            bay_id = a["bay_id"]
            workload = self.blocks[b_id].get("workload", self.blocks[b_id]["processing_time"])
            bay_workloads[bay_id] += workload
            bay_blocks[bay_id].append(b_id)

        worst_bay = bay_workloads.index(max(bay_workloads))
        candidate_blocks = bay_blocks[worst_bay]
        ripped = random.sample(candidate_blocks, min(n, len(candidate_blocks)))

        if len(ripped) < n:
            remaining = [s[0] for s in seq if s[0] not in ripped]
            ripped.extend(random.sample(remaining, min(n - len(ripped), len(remaining))))

        new_seq = [s for s in seq if s[0] not in ripped]
        return new_seq, ripped

    def destroy_adjacent_window(self, seq, assigns, n=10):
        if len(seq) <= n:
            return [], [s[0] for s in seq]
        start_idx = random.randint(0, len(seq) - n)
        ripped = [seq[i][0] for i in range(start_idx, start_idx + n)]
        new_seq = [s for s in seq if s[0] not in ripped]
        return new_seq, ripped

    def destroy_random(self, seq, n=10):
        if len(seq) <= n:
            return [], [s[0] for s in seq]
        ripped_entries = random.sample(seq, n)
        ripped = [s[0] for s in ripped_entries]
        new_seq = [s for s in seq if s[0] not in ripped]
        return new_seq, ripped

    # =========================================================================
    # REPAIR OPERATORS
    # =========================================================================

    def _get_valid_orients(self, b_id, bay_id, cacher):
        valid = []
        for oi in range(len(self.blocks[b_id]["shape"])):
            shape = cacher.get_shape(b_id, oi)['bbox']
            eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
            eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
            if eff_w <= self.bays[bay_id]["width"] + 1e-6 and eff_h <= self.bays[bay_id]["height"] + 1e-6:
                valid.append(oi)
        return valid

    def repair_edd_chronological(self, seq, ripped_blocks, cacher):
        new_seq = list(seq)
        for b_id in ripped_blocks:
            blk = self.blocks[b_id]
            due = blk["due_date"]
            rel = blk.get("release_time", 0)

            prefs = blk.get("bay_preferences", [0] * self.n_bays)
            bays_by_pref = sorted(range(self.n_bays), key=lambda x: prefs[x], reverse=True)

            chosen_bay = bays_by_pref[0]
            chosen_orient = 0
            for bay in bays_by_pref:
                valid_o = self._get_valid_orients(b_id, bay, cacher)
                if valid_o:
                    chosen_bay = bay
                    chosen_orient = valid_o[0]
                    break

            insert_idx = len(new_seq)
            for idx, (curr_b_id, _, _) in enumerate(new_seq):
                curr_due = self.blocks[curr_b_id]["due_date"]
                if due < curr_due or (due == curr_due and rel < self.blocks[curr_b_id].get("release_time", 0)):
                    insert_idx = idx
                    break

            new_seq.insert(insert_idx, (b_id, chosen_bay, chosen_orient))
        return new_seq

    def repair_best_bay(self, seq, ripped_blocks, cacher):
        new_seq = list(seq)
        bay_counts = [0] * self.n_bays
        for _, b, _ in new_seq:
            bay_counts[b] += 1

        for b_id in ripped_blocks:
            blk = self.blocks[b_id]
            prefs = blk.get("bay_preferences", [0] * self.n_bays)

            def bay_score(bid):
                return prefs[bid] * 10 - bay_counts[bid]

            ranked_bays = sorted(range(self.n_bays), key=bay_score, reverse=True)
            chosen_bay = ranked_bays[0]
            chosen_orient = 0
            for bay in ranked_bays:
                valid_o = self._get_valid_orients(b_id, bay, cacher)
                if valid_o:
                    chosen_bay = bay
                    chosen_orient = random.choice(valid_o)
                    break

            bay_counts[chosen_bay] += 1

            due = blk["due_date"]
            insert_idx = len(new_seq)
            for idx, (curr_b_id, _, _) in enumerate(new_seq):
                if due < self.blocks[curr_b_id]["due_date"]:
                    insert_idx = idx
                    break

            new_seq.insert(insert_idx, (b_id, chosen_bay, chosen_orient))
        return new_seq

    def repair_slack_order(self, seq, ripped_blocks, cacher):
        new_seq = list(seq)

        def get_slack(bid):
            b = self.blocks[bid]
            return b["due_date"] - b.get("release_time", 0) - b["processing_time"]

        sorted_ripped = sorted(ripped_blocks, key=get_slack)

        for b_id in sorted_ripped:
            blk = self.blocks[b_id]
            prefs = blk.get("bay_preferences", [0] * self.n_bays)
            bays_by_pref = sorted(range(self.n_bays), key=lambda x: prefs[x], reverse=True)

            chosen_bay = bays_by_pref[0]
            chosen_orient = 0
            for bay in bays_by_pref:
                valid_o = self._get_valid_orients(b_id, bay, cacher)
                if valid_o:
                    chosen_bay = bay
                    chosen_orient = valid_o[0]
                    break

            due = blk["due_date"]
            insert_idx = len(new_seq)
            for idx, (curr_b_id, _, _) in enumerate(new_seq):
                if due < self.blocks[curr_b_id]["due_date"]:
                    insert_idx = idx
                    break

            new_seq.insert(insert_idx, (b_id, chosen_bay, chosen_orient))
        return new_seq

    # =========================================================================
    # LOCAL SEARCH MUTATORS (FAST)
    # =========================================================================

    def mutate_adjacent_swap(self, seq):
        """Swaps two adjacent blocks in the sequence (super fast with prefix cache)."""
        if len(seq) < 2:
            return list(seq)
        new_seq = list(seq)
        i = random.randint(0, len(seq) - 2)
        new_seq[i], new_seq[i + 1] = new_seq[i + 1], new_seq[i]
        return new_seq

    def mutate_tardy_advance(self, seq, assigns):
        """Finds a tardy block and advances it earlier in the sequence."""
        if not assigns:
            return self.mutate_adjacent_swap(seq)

        tardy_bids = []
        for a in assigns:
            b_id = a["block_id"]
            if a["exit_time"] > self.blocks[b_id]["due_date"]:
                tardy_bids.append(b_id)

        if not tardy_bids:
            return self.mutate_adjacent_swap(seq)

        target_bid = random.choice(tardy_bids)
        cur_idx = -1
        for idx, (bid, bay, orient) in enumerate(seq):
            if bid == target_bid:
                cur_idx = idx
                break

        if cur_idx <= 0:
            return self.mutate_adjacent_swap(seq)

        # Advance by 1 to 5 positions
        step = random.randint(1, min(5, cur_idx))
        new_seq = list(seq)
        elem = new_seq.pop(cur_idx)
        new_seq.insert(cur_idx - step, elem)
        return new_seq

    def mutate_sequence(self, seq, assigns, cacher, progress=0.0, stagnation=0):
        # 25% chance of lightweight local search mutation in mid/late search
        if progress > 0.35 and random.random() < 0.25:
            if random.random() < 0.5:
                return self.mutate_tardy_advance(seq, assigns), 0, 0
            else:
                return self.mutate_adjacent_swap(seq), 0, 0

        # Adaptive destroy sizing based on search progress and stagnation
        if progress < 0.30:
            base_min, base_max = 6, 14
        elif progress < 0.70:
            base_min, base_max = 4, 10
        else:
            base_min, base_max = 2, 6

        if stagnation > 8:
            base_min += 4
            base_max += 6

        d_size = random.randint(base_min, min(base_max, max(2, len(seq) // 4)))

        d_op = self.destroy_bandit.select()

        if d_op == 0:
            new_seq, ripped = self.destroy_worst_tardiness(seq, assigns, n=d_size)
        elif d_op == 1:
            new_seq, ripped = self.destroy_bottleneck_window(seq, assigns, n=d_size)
        elif d_op == 2:
            new_seq, ripped = self.destroy_bay_imbalance(seq, assigns, n=d_size)
        elif d_op == 3:
            new_seq, ripped = self.destroy_random(seq, n=d_size)
        else:
            new_seq, ripped = self.destroy_adjacent_window(seq, assigns, n=d_size)

        r_op = self.repair_bandit.select()

        if r_op == 0:
            final_seq = self.repair_edd_chronological(new_seq, ripped, cacher)
        elif r_op == 1:
            final_seq = self.repair_best_bay(new_seq, ripped, cacher)
        else:
            final_seq = self.repair_slack_order(new_seq, ripped, cacher)

        return final_seq, d_op, r_op

    def optimize(self, time_limit=290.0, initial_sequence=None):
        start_time = time.monotonic()
        soft_deadline = start_time + max(5.0, time_limit - 1.5)

        cacher = ShapeCacher(self.blocks)

        if initial_sequence is not None:
            current_seq = list(initial_sequence)
        else:
            current_seq = self.generate_initial_sequence(cacher)

        local_packer = SequencePacker(self.prob_info, cacher)
        current_score, current_assigns = local_packer.evaluate_sequence(current_seq, soft_deadline=soft_deadline)

        if current_score == float('inf'):
            return float('inf'), None

        best_seq = list(current_seq)
        best_score = current_score
        initial_score = current_score
        best_assigns = current_assigns

        # DYNAMIC SIMULATED ANNEALING
        T0 = max(1000.0, initial_score * 0.05)
        T_end = max(1.0, T0 * 0.0001)

        iters = 0
        last_iter_time = 0.0
        accepted_count = 0
        improving_count = 0
        stagnation = 0

        while time.monotonic() - start_time < time_limit:
            elapsed = time.monotonic() - start_time
            if iters > 0 and (time_limit - elapsed) < last_iter_time * 1.2:
                break

            progress = min(1.0, elapsed / max(1.0, time_limit))
            iter_start = time.monotonic()
            
            new_seq, d_op, r_op = self.mutate_sequence(
                current_seq, current_assigns, cacher, progress=progress, stagnation=stagnation
            )
            if new_seq is None:
                continue

            new_score, new_assigns = local_packer.evaluate_sequence(new_seq, soft_deadline=soft_deadline)
            last_iter_time = time.monotonic() - iter_start

            T = T0 * math.pow(T_end / T0, progress)

            self.destroy_uses[d_op] += 1
            self.repair_uses[r_op] += 1

            if new_score < float('inf'):
                delta = new_score - current_score

                if delta < 0:
                    accepted = True
                else:
                    accept_prob = math.exp(-min(50.0, delta / max(1.0, T)))
                    accepted = random.random() < accept_prob

                improved = new_score < best_score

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

                if accepted:
                    accepted_count += 1
                    current_seq = new_seq
                    current_score = new_score
                    current_assigns = new_assigns

                    if current_score < best_score:
                        improving_count += 1
                        best_score = current_score
                        best_seq = list(current_seq)
                        best_assigns = current_assigns
                        stagnation = 0
                    else:
                        stagnation += 1
                else:
                    stagnation += 1

            iters += 1

        print(f"INITIAL_OBJ: {initial_score:.2f}")
        print(f"FINAL_OBJ: {best_score:.2f}")
        print(f"TOTAL_ITERS: {iters}")
        print(f"ACCEPTED: {accepted_count} IMPROVING: {improving_count}")

        return best_score, best_assigns
