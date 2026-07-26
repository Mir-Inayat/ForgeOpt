import math
from shapely.geometry import Polygon as ShapelyPolygon
from shapely.strtree import STRtree
from shapely import affinity
import utils

class ShapeCacher:
    def __init__(self, blocks_data):
        self.blocks_data = blocks_data
        # cache[block_id][orient_idx] = {'polygons': [...], 'bbox': (min_x, min_y, max_x, max_y), 'num_layers': N, 'layer_bboxes': [...], 'is_rect': [...]}
        self.cache = {}
        for bi, blk in enumerate(blocks_data):
            self.cache[bi] = {}
            for oi, orient in enumerate(blk["shape"]):
                layers = utils._resolve_layers(orient["layers"])
                polys = []
                all_verts = []
                layer_bboxes = []
                is_rect_list = []
                # Find reference point from first vertex of first layer
                ref_x, ref_y = 0.0, 0.0
                if layers and layers[0]:
                    ref_x, ref_y = layers[0][0]
                
                for l in layers:
                    if not l:
                        polys.append(None)
                        layer_bboxes.append(None)
                        is_rect_list.append(False)
                        continue
                    # Translate to put reference point at (0,0)
                    shifted_l = utils._translate_verts(l, -ref_x, -ref_y)
                    poly = utils._poly_from_verts_cached(tuple(tuple(v) for v in shifted_l))
                    polys.append(poly)
                    all_verts.extend(shifted_l)
                    
                    xs = [v[0] for v in shifted_l]
                    ys = [v[1] for v in shifted_l]
                    l_bbox = (min(xs), min(ys), max(xs), max(ys))
                    layer_bboxes.append(l_bbox)
                    
                    # Axis-aligned rectangle detection
                    rect = False
                    if len(shifted_l) in (4, 5):
                        w = l_bbox[2] - l_bbox[0]
                        h = l_bbox[3] - l_bbox[1]
                        if poly is not None and abs(poly.area - (w * h)) < 1e-5:
                            rect = True
                    is_rect_list.append(rect)
                
                bbox = utils._bounding_box(all_verts) if all_verts else (0.0, 0.0, 1.0, 1.0)
                self.cache[bi][oi] = {
                    'polygons': polys,
                    'bbox': bbox,
                    'num_layers': len(polys),
                    'layer_bboxes': layer_bboxes,
                    'is_rect': is_rect_list
                }

    def get_shape(self, block_id, orient_idx):
        return self.cache[block_id][orient_idx]


class GeometryOracle:
    def __init__(self, bay_width, bay_height, shape_cacher):
        self.width = bay_width
        self.height = bay_height
        self.shape_cacher = shape_cacher
        
        self.placed_blocks = []
        self.placed_polys = []
        self.poly_metadata = [] # stores (block_idx, layer_idx)
        self.tree = None

    def snapshot_state(self):
        return {
            'blocks_len': len(self.placed_blocks),
            'polys_len': len(self.placed_polys),
            'metadata_len': len(self.poly_metadata)
        }
        
    def rollback_to_snapshot(self, state):
        if len(self.placed_blocks) == state['blocks_len']:
            return # Nothing to rollback
            
        self.placed_blocks = self.placed_blocks[:state['blocks_len']]
        self.placed_polys = self.placed_polys[:state['polys_len']]
        self.poly_metadata = self.poly_metadata[:state['metadata_len']]
        
        if self.placed_polys:
            self.tree = STRtree(self.placed_polys)
        else:
            self.tree = None

    def add_block(self, block_id, x, y, orient_idx, entry_time, exit_time):
        shape = self.shape_cacher.get_shape(block_id, orient_idx)
        b_idx = len(self.placed_blocks)
        
        self.placed_blocks.append({
            'block_id': block_id,
            'x': x, 'y': y, 'orient_idx': orient_idx,
            'entry_time': entry_time, 'exit_time': exit_time,
            'bbox': (shape['bbox'][0] + x, shape['bbox'][1] + y, shape['bbox'][2] + x, shape['bbox'][3] + y)
        })
        
        layer_bboxes = shape.get('layer_bboxes', [None] * len(shape['polygons']))
        is_rect = shape.get('is_rect', [False] * len(shape['polygons']))

        for k, p in enumerate(shape['polygons']):
            if p is not None:
                trans_p = affinity.translate(p, xoff=x, yoff=y)
                self.placed_polys.append(trans_p)
                l_b = layer_bboxes[k]
                l_b_trans = (l_b[0] + x, l_b[1] + y, l_b[2] + x, l_b[3] + y) if l_b else trans_p.bounds
                self.poly_metadata.append((b_idx, k, l_b_trans, is_rect[k]))
                
        # Rebuild STRtree
        if self.placed_polys:
            from solver_profiler import PROFILER
            PROFILER.inc_counter("geom_strtree_rebuilds")
            self.tree = STRtree(self.placed_polys)

    def get_spatial_conflicts(self, block_id, x, y, orient_idx):
        """
        Returns a dict mapping exist_block_idx -> list of (k, j) overlapping layers.
        k is new block layer, j is exist block layer.
        Returns None if out of bounds.
        """
        from solver_profiler import PROFILER
        PROFILER.inc_counter("geom_get_conflicts_calls")
        shape = self.shape_cacher.get_shape(block_id, orient_idx)
        min_x = shape['bbox'][0] + x
        min_y = shape['bbox'][1] + y
        max_x = shape['bbox'][2] + x
        max_y = shape['bbox'][3] + y
        
        # Bay bounds check
        if min_x < 0 or min_y < 0 or max_x > self.width + 1e-6 or max_y > self.height + 1e-6:
            PROFILER.inc_counter("geom_candidates_rejected_bay_bounds")
            return None
            
        conflicts = {}
        if not self.placed_blocks:
            return conflicts
            
        new_polys = [None] * len(shape['polygons'])
        layer_bboxes = shape.get('layer_bboxes', [None] * len(shape['polygons']))
        is_rect = shape.get('is_rect', [False] * len(shape['polygons']))
                     
        new_bbox_poly = ShapelyPolygon([(min_x, min_y), (max_x, min_y), (max_x, max_y), (min_x, max_y)])
        
        # Query STRtree
        candidate_indices = self.tree.query(new_bbox_poly)
        
        for idx in candidate_indices:
            exist_b_idx, j, e_b, exist_is_rect = self.poly_metadata[idx]
            exist_poly = self.placed_polys[idx]
            
            for k, pN_untrans in enumerate(shape['polygons']):
                if pN_untrans is None: continue
                
                n_b_u = layer_bboxes[k] if layer_bboxes[k] else pN_untrans.bounds
                if n_b_u is None: continue
                n_b_0 = n_b_u[0] + x
                n_b_1 = n_b_u[1] + y
                n_b_2 = n_b_u[2] + x
                n_b_3 = n_b_u[3] + y
                
                if n_b_0 >= e_b[2] - 1e-6 or n_b_2 <= e_b[0] + 1e-6:
                    PROFILER.inc_counter("geom_candidates_rejected_aabb")
                    continue
                if n_b_1 >= e_b[3] - 1e-6 or n_b_3 <= e_b[1] + 1e-6:
                    PROFILER.inc_counter("geom_candidates_rejected_aabb")
                    continue
                
                # Rectangle Fast-Path
                if is_rect[k] and exist_is_rect:
                    PROFILER.inc_counter("geom_exact_polygon_accepts")
                    if exist_b_idx not in conflicts:
                        conflicts[exist_b_idx] = []
                    conflicts[exist_b_idx].append((k, j))
                    continue

                try:
                    if new_polys[k] is None:
                        new_polys[k] = affinity.translate(pN_untrans, xoff=x, yoff=y)
                    new_poly = new_polys[k]
                    # Precise Shapely intersection
                    PROFILER.inc_counter("geom_exact_polygon_checks")
                    if new_poly.intersects(exist_poly):
                        inter = new_poly.intersection(exist_poly)
                        if not inter.is_empty and inter.area > 0:
                            PROFILER.inc_counter("geom_exact_polygon_accepts")
                            if exist_b_idx not in conflicts:
                                conflicts[exist_b_idx] = []
                            conflicts[exist_b_idx].append((k, j))
                except Exception:
                    pass
                    
        return conflicts



    def find_earliest_slot(self, block_id, x, y, orient_idx, r_time, proc):
        conflicts = self.get_spatial_conflicts(block_id, x, y, orient_idx)
        if conflicts is None:
            return None, None # Out of bounds
            
        candidate_entries = {r_time}
        for b in self.placed_blocks:
            if b['exit_time'] > r_time:
                candidate_entries.add(b['exit_time'])
                
        for entry in sorted(candidate_entries):
            entry = max(r_time, entry)
            exit_t = entry + proc
            
            valid = True
            for b_idx, overlaps in conflicts.items():
                E = self.placed_blocks[b_idx]
                E_a, E_e = E['entry_time'], E['exit_time']
                
                # Check 1: N entering hits E?
                if E_a <= entry < E_e and any(j >= k for k, j in overlaps):
                    valid = False; break
                # Check 2: N exiting hits E?
                if E_a < exit_t <= E_e and any(j >= k for k, j in overlaps):
                    valid = False; break
                # Check 3: E entering hits N?
                if entry <= E_a < exit_t and any(k >= j for k, j in overlaps):
                    valid = False; break
                # Check 4: E exiting hits N?
                if entry < E_e <= exit_t and any(k >= j for k, j in overlaps):
                    valid = False; break
                # Check 5: Co-presence collision?
                if max(entry, E_a) < min(exit_t, E_e) and any(j == k for k, j in overlaps):
                    valid = False; break
                    
            if valid:
                return entry, exit_t
                
        return None, None


