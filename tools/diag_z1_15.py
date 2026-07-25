import time
import json
import sys
import os

sys.path.insert(0, os.path.abspath('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline'))
import myalgorithm
import alns_optimizer
from sequence_packer import SequencePacker

# Global counters
current_n_normal = 0
current_n_fallback = 0
current_n_fallback_neg = 0

first_fallback_info = None
first_fallback_captured = False
iter_has_fallback = False

total_n_input = 0
total_n_normal = 0
total_n_fallback = 0
total_n_fallback_neg = 0

t_normal_placement = 0.0
t_fallback_eval = 0.0

fallback_eval_accepted = None

orig_find_delayed_placement = alns_optimizer._find_delayed_placement

def hooked_find_delayed(bid, block, bays, oracles, fn, cacher, earliest_entry):
    global current_n_normal, current_n_fallback, current_n_fallback_neg
    global t_normal_placement, first_fallback_info, first_fallback_captured
    
    t0 = time.perf_counter()
    res = orig_find_delayed_placement(bid, block, bays, oracles, fn, cacher, earliest_entry)
    t1 = time.perf_counter()
    
    t_normal_placement += (t1 - t0)
    
    if res is not None:
        current_n_normal += 1
    else:
        current_n_fallback += 1
        D_i = float(block["due_date"])
        P_i = float(block["processing_time"])
        computed_entry = D_i - P_i
        if computed_entry < 0:
            current_n_fallback_neg += 1
            
        if not first_fallback_captured:
            first_fallback_info = {
                'bid': bid,
                'due': D_i,
                'P': P_i,
                'computed_entry': computed_entry
            }
            first_fallback_captured = True
            
    return res

alns_optimizer._find_delayed_placement = hooked_find_delayed


orig_slack_pack = alns_optimizer.alns_slack_pack_repair

def hooked_slack_pack(new_seq, ripped_ids, cacher, state, rnd_state, assigns):
    global total_n_input, total_n_normal, total_n_fallback, total_n_fallback_neg
    global current_n_normal, current_n_fallback, current_n_fallback_neg
    global iter_has_fallback
    
    total_n_input += len(ripped_ids)
    
    current_n_normal = 0
    current_n_fallback = 0
    current_n_fallback_neg = 0
    
    res = orig_slack_pack(new_seq, ripped_ids, cacher, state, rnd_state, assigns)
    
    total_n_normal += current_n_normal
    total_n_fallback += current_n_fallback
    total_n_fallback_neg += current_n_fallback_neg
    
    if current_n_fallback > 0:
        iter_has_fallback = True
    else:
        iter_has_fallback = False
        
    return res

alns_optimizer.alns_slack_pack_repair = hooked_slack_pack


orig_evaluate = SequencePacker.evaluate_sequence

def hooked_evaluate(self, sequence, soft_deadline=None):
    global iter_has_fallback, fallback_eval_accepted, t_fallback_eval
    
    t0 = time.perf_counter()
    res = orig_evaluate(self, sequence, soft_deadline)
    t1 = time.perf_counter()
    
    if iter_has_fallback:
        t_fallback_eval += (t1 - t0)
        if fallback_eval_accepted is None:
            score, assigns = res
            fallback_eval_accepted = (score < float('inf'))
            
    return res

SequencePacker.evaluate_sequence = hooked_evaluate

def run_diagnostic(prob_path, timelimit, instance_name):
    global total_n_input, total_n_normal, total_n_fallback, total_n_fallback_neg
    global first_fallback_info, first_fallback_captured, fallback_eval_accepted
    global t_normal_placement, t_fallback_eval
    global iter_has_fallback
    
    # Reset
    total_n_input = 0
    total_n_normal = 0
    total_n_fallback = 0
    total_n_fallback_neg = 0
    first_fallback_info = None
    first_fallback_captured = False
    fallback_eval_accepted = None
    t_normal_placement = 0.0
    t_fallback_eval = 0.0
    iter_has_fallback = False
    
    with open(prob_path) as f:
        prob = json.load(f)
    
    import random, numpy
    random.seed(42)
    numpy.random.seed(42)
    
    myalgorithm.algorithm(prob, timelimit=timelimit)
    
    res = {
        'instance': instance_name,
        'n_input': total_n_input,
        'n_normal': total_n_normal,
        'n_fallback': total_n_fallback,
        'n_fallback_neg': total_n_fallback_neg,
        'first_fallback_info': first_fallback_info,
        'fallback_eval_accepted': fallback_eval_accepted,
        't_normal': t_normal_placement,
        't_fallback_eval': t_fallback_eval
    }
    return res

if __name__ == '__main__':
    res1 = run_diagnostic('C:/Users/inayat/Desktop/HardestChallenge/train/prob_1.json', 60.0, 'prob_1')
    res5 = run_diagnostic('C:/Users/inayat/Desktop/HardestChallenge/train/prob_5.json', 60.0, 'prob_5')
    res17 = run_diagnostic('C:/Users/inayat/Desktop/HardestChallenge/train/prob_17.json', 60.0, 'prob_17')
    
    results = [res1, res5, res17]
    
    print("\n\n" + "="*50)
    print("CSV: instance, n_input, n_normal, n_fallback, n_negative_entry")
    for r in results:
        print(f"{r['instance']}, {r['n_input']}, {r['n_normal']}, {r['n_fallback']}, {r['n_fallback_neg']}")
        
    print("\nTable 2: First-Fallback Details")
    for r in results:
        fi = r['first_fallback_info']
        if fi:
            accepted = "YES" if r['fallback_eval_accepted'] else "NO"
            print(f"{r['instance']} | block: {fi['bid']}, due: {fi['due']}, P: {fi['P']}, entry: {fi['computed_entry']} | Eval Accepted: {accepted}")
        else:
            print(f"{r['instance']} | None")
            
    print("\nTable 3: Wallclock Split")
    for r in results:
        print(f"{r['instance']} | t_normal_placement: {r['t_normal']:.3f}s | t_fallback_eval (added time): {r['t_fallback_eval']:.3f}s")
