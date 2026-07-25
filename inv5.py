import json
import glob
import sys
sys.path.append('ogc2026/baseline')
from sequence_packer import SequencePacker
from geometry_oracle import ShapeCacher
from shapely.geometry import box

def check_overlaps():
    for path in sorted(glob.glob('train/prob_[1-4].json')):
        d = json.load(open(path))
        shape_cacher = ShapeCacher(d['blocks'])
        packer = SequencePacker(d, shape_cacher)
        
        # Identity sequence: block_id, bay_id, orient_idx=0
        # Wait, identity sequence needs bay assignment. We'll use baseline greedy to get a sequence?
        # Actually, let's just generate a sequence where bay = 0, orient = 0 for all blocks, or 
        # use the first fit bay. Wait, evaluate_sequence expects the sequence to have bay_ids.
        # Let's write a small loop to generate a sequence like baseline_greedy does.
        # But even simpler: just randomly assign bays and evaluate. We just want to check the final placed_blocks!
        
        import random
        random.seed(42)
        n_blocks = len(d['blocks'])
        n_bays = len(d['bays'])
        seq = [(i, random.randint(0, n_bays-1), 0) for i in range(n_blocks)]
        
        # Evaluate it
        packer.evaluate_sequence(seq)
        
        total_spatiotemporal_overlaps = 0
        total_conflicts = 0
        counterexamples = 0
        
        for bay_id in range(n_bays):
            placed = packer.bay_placed_blocks[bay_id]
            for i in range(len(placed)):
                for j in range(i + 1, len(placed)):
                    A = placed[i]
                    B = placed[j]
                    
                    # Time overlap
                    if max(A.entry_time, B.entry_time) < min(A.exit_time, B.exit_time):
                        # 2D BBox overlap
                        if A.min_x < B.max_x and A.max_x > B.min_x and A.min_y < B.max_y and A.max_y > B.min_y:
                            # 2D Polygon overlap
                            # A.prepared_polys against B's un-prepared polys?
                            # Wait, we can just check if ANY poly in A intersects ANY poly in B
                            poly_overlap = False
                            for pa in A.polys_translated:
                                if not pa: continue
                                for pb in B.polys_translated:
                                    if not pb: continue
                                    if pa.intersects(pb):
                                        poly_overlap = True
                                        break
                                if poly_overlap: break
                            
                            if poly_overlap:
                                total_spatiotemporal_overlaps += 1
                                # Did they conflict? If they did, then during evaluate_sequence, one would have pushed the other's entry_time!
                                # Wait! If they had a collision, the loop pushes the entry_time so they NO LONGER overlap in time!
                                # BUT since we are checking AFTER they are placed, if they STILL overlap in time AND 2D space,
                                # it means `_get_conflicts` did NOT consider it a collision!
                                # Let's re-run _get_conflicts manually to see if it reports a collision.
                                # Actually, any time overlap + 2D overlap in the final state IS a counterexample,
                                # because a true collision would have pushed them apart!
                                counterexamples += 1

        print(f"{path}: {n_blocks} blocks, {total_spatiotemporal_overlaps} spatiotemporally-overlapping pairs, {counterexamples} counterexamples -> {'single-layer OK' if counterexamples == 0 else 'NEED PER-LAYER'}")

check_overlaps()
