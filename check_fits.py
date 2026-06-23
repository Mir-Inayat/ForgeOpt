import json
import sys
import os
import math

sys.path.append(os.path.join(os.path.dirname(__file__), 'ogc2026', 'baseline'))
from geometry_oracle import ShapeCacher

if __name__ == "__main__":
    prob_info = json.load(open('train/prob_1.json'))
    shape_cacher = ShapeCacher(prob_info['blocks'])
    bays = prob_info['bays']
    
    for bi in range(len(prob_info['blocks'])):
        shape = shape_cacher.get_shape(bi, 0)
        blk_bb = shape['bbox']
        eff_w = math.ceil(blk_bb[2] - blk_bb[0])
        eff_h = math.ceil(blk_bb[3] - blk_bb[1])
        for bid, bay in enumerate(bays):
            if eff_w > bay['width'] or eff_h > bay['height']:
                print(f"Block {bi} (eff_w={eff_w}, eff_h={eff_h}) DOES NOT FIT in Bay {bid} (w={bay['width']}, h={bay['height']})")
