import json, sys, os
sys.path.insert(0, os.path.abspath('ogc2026/baseline'))
import hybrid_engine
import baseline_greedy
import unittest.mock

def quick_eval(sol, prob_info):
    score = 0
    ops_by_t = sol['operations']
    exit_times = {}
    for t, ops in ops_by_t.items():
        for op in ops:
            if op['type'] == 'EXIT':
                exit_times[op['block_id']] = int(t)
    for bi, b in enumerate(prob_info['blocks']):
        if bi in exit_times:
            lateness = max(0, exit_times[bi] - b['due_date'])
            workload = b.get('workload', max(b.get('area', 0.0) * b['processing_time'], 0.0))
            score += lateness * workload
    return score

def _generate_edd_sequence(prob_info):
    import math
    blocks = prob_info["blocks"]
    bays = prob_info["bays"]
    n_bays = len(bays)
    blocks_with_id = [(i, b) for i, b in enumerate(blocks)]
    blocks_sorted = sorted(blocks_with_id, key=lambda x: (x[1]["due_date"], x[1]["processing_time"]))
    seq = []
    for bi, b in blocks_sorted:
        seq.append({'block_id': bi, 'bay_id': None, 'start_time': b['release_time']})
    return seq

def _generate_priority_sequence(prob_info):
    blocks = prob_info["blocks"]
    def compute_priority_scores(blocks, current_time=0.0, alpha=0.5, gamma=2.0, beta=0.5, epsilon=1e-9):
        if not blocks: return []
        def workload(block):
            if 'workload' in block: return max(float(block['workload']), 0.0)
            return max(float(block.get('area', 0.0)) * float(block['processing_time']), 0.0)
        workloads = [workload(block) for block in blocks]
        mean_workload = max(sum(workloads) / len(workloads), epsilon)
        def priority(item):
            block, block_workload = item
            due_date = float(block['due_date'])
            release_time = float(block.get('release_time', 0.0))
            processing_time = max(float(block['processing_time']), epsilon)
            effective_time = max(float(current_time), release_time)
            time_to_due = due_date - effective_time
            slack = time_to_due - processing_time
            critical_ratio = time_to_due / processing_time
            cr_urgency = 1.0 / max(critical_ratio, epsilon)
            positive_slack = max(slack, epsilon)
            slack_urgency = processing_time / positive_slack
            lateness_risk = max(0.0, -slack) / processing_time
            gravity = (block_workload / mean_workload) ** beta
            return gravity * (cr_urgency + alpha * slack_urgency + gamma * lateness_risk)
        blocks_with_idx = [{'block': b, 'idx': i} for i, b in enumerate(blocks)]
        ranked = [(priority((item['block'], block_workload)), item) for item, block_workload in zip(blocks_with_idx, workloads)]
        ranked.sort(key=lambda pair: (-pair[0], float(pair[1]['block']['due_date']), -float(pair[1]['block']['processing_time'])))
        return [item['idx'] for _, item in ranked]
    sorted_indices = compute_priority_scores(blocks)
    seq = []
    for bi in sorted_indices:
        b = blocks[bi]
        seq.append({'block_id': bi, 'bay_id': None, 'start_time': b['release_time']})
    return seq

def run_ab_test():
    print("| Instance | Blocks | EDD Score | SAWCRI Score |")
    print("|---|---|---|---|")
    for i in range(1, 6):
        with open(f'train/prob_{i}.json') as f:
            prob_info = json.load(f)
        n_blocks = len(prob_info['blocks'])
        
        with unittest.mock.patch('hybrid_engine.SchedulingAgent') as MockAgent:
            instance = MockAgent.return_value
            instance.solve.return_value = None # Force fallback
            
            # EDD run
            with unittest.mock.patch('hybrid_engine.compute_priority_scores', return_value=[x['block_id'] for x in _generate_edd_sequence(prob_info)]):
                sol_edd = hybrid_engine.algorithm(prob_info, timelimit=30.0)
                edd_score = quick_eval(sol_edd, prob_info)
            
            # Priority Index run
            with unittest.mock.patch('hybrid_engine.compute_priority_scores', return_value=[x['block_id'] for x in _generate_priority_sequence(prob_info)]):
                sol_prio = hybrid_engine.algorithm(prob_info, timelimit=30.0)
                prio_score = quick_eval(sol_prio, prob_info)
                
            print(f"| prob_{i}.json | {n_blocks} | {edd_score:.0f} | {prio_score:.0f} |")

if __name__ == '__main__':
    run_ab_test()
