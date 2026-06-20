import json
import time
import cProfile
import pstats
with open('../../train2/prob_36.json', 'r') as f:
    prob_info = json.load(f)

from geometry_oracle import ShapeCacher
cacher = ShapeCacher(prob_info['blocks'])
from sequence_packer import SequencePacker
packer = SequencePacker(prob_info, cacher)

blocks_with_id = [(i, b) for i, b in enumerate(prob_info['blocks'])]
blocks_sorted = sorted(blocks_with_id, key=lambda x: x[1]['due_date'])
dummy_seq = []
import math
for bi, b in blocks_sorted:
    prefs = b.get('bay_preferences', [0]*len(prob_info['bays']))
    bays_ordered = sorted(range(len(prob_info['bays'])), key=lambda x: prefs[x], reverse=True)
    chosen_bay = bays_ordered[0]
    chosen_orient = 0
    found = False
    for bay_id in bays_ordered:
        for oi in range(len(b['shape'])):
            shape = cacher.get_shape(bi, oi)['bbox']
            eff_w = math.ceil(-shape[0] - 1e-6) + shape[2]
            eff_h = math.ceil(-shape[1] - 1e-6) + shape[3]
            if eff_w <= prob_info['bays'][bay_id]['width'] + 1e-6 and eff_h <= prob_info['bays'][bay_id]['height'] + 1e-6:
                chosen_bay = bay_id
                chosen_orient = oi
                found = True
                break
        if found: break
    dummy_seq.append((bi, chosen_bay, chosen_orient))

packer.evaluate_sequence(dummy_seq)

import copy
mutated_seq = copy.deepcopy(dummy_seq)
mutated_seq[200], mutated_seq[201] = mutated_seq[201], mutated_seq[200]

cProfile.run('packer.evaluate_sequence(mutated_seq)', 'real_profile_results')
p = pstats.Stats('real_profile_results')
p.strip_dirs().sort_stats('cumtime').print_stats(30)
