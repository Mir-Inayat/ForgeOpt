import math
from shapely.geometry import box
from shapely import affinity
from geometry_oracle import ShapeCacher, GeometryOracle

class BlastRadiusCalculator:
    """
    Calculates the Blast Radius (affected blocks) and Frozen blocks for a disruption event.
    """
    def __init__(self, bay_width, bay_height, shape_cacher, initial_schedule):
        self.bay_width = bay_width
        self.bay_height = bay_height
        self.shape_cacher = shape_cacher
        self.initial_schedule = initial_schedule

    def calculate_blast_radius(self, event):
        """
        Implements the 3-step algorithm from ADR-001:
        1. Initial Seed Generation
        2. Constraint Propagation (Ripple Effect)
        3. Termination
        """
        event_type = event.get("event_type")
        
        affected = set()
        frozen = {b['block_id']: b for b in self.initial_schedule}
        
        # 1. Initial Seed Generation
        if event_type == "RESOURCE_OUTAGE":
            bay_id = event.get("bay_id")
            crane_id = event.get("crane_id")
            t_start = event.get("start_time")
            t_end = event.get("end_time")
            if t_end is None:
                t_end = float('inf')
                
            for b in self.initial_schedule:
                # Depending on data model, block might have assigned_crane. 
                # We check temporal overlap with the outage window.
                if b.get("crane_id") == crane_id and (b.get("bay_id") == bay_id or not bay_id):
                    if not (b["exit_time"] <= t_start or b["entry_time"] >= t_end):
                        affected.add(b["block_id"])
                        
        elif event_type == "DYNAMIC_INJECTION":
            rush_block = event.get("block", {})
            rush_id = rush_block.get("block_id")
            if rush_id:
                affected.add(rush_id)
            
        elif event_type == "TEMPORAL_SHIFT":
            affected.add(event.get("block_id"))
            
        elif event_type == "SPATIAL_THROTTLING":
            bay_id = event.get("bay_id")
            z_xmin = event.get("x_min", 0)
            z_ymin = event.get("y_min", 0)
            z_xmax = event.get("x_max", 0)
            z_ymax = event.get("y_max", 0)
            t_start = event.get("start_time", 0)
            t_end = event.get("end_time", float('inf'))
            
            zone_box = box(z_xmin, z_ymin, z_xmax, z_ymax)
            
            for b in self.initial_schedule:
                if b.get("bay_id") == bay_id or not bay_id:
                    if not (b["exit_time"] <= t_start or b["entry_time"] >= t_end):
                        shape = self.shape_cacher.get_shape(b['block_id'], b['orient_idx'])
                        b_xmin = shape['bbox'][0] + b['x']
                        b_ymin = shape['bbox'][1] + b['y']
                        b_xmax = shape['bbox'][2] + b['x']
                        b_ymax = shape['bbox'][3] + b['y']
                        b_box = box(b_xmin, b_ymin, b_xmax, b_ymax)
                        if b_box.intersects(zone_box):
                            poly_intersects = False
                            for p in shape['polygons']:
                                if p is not None:
                                    trans_p = affinity.translate(p, xoff=b['x'], yoff=b['y'])
                                    if trans_p.intersects(zone_box):
                                        poly_intersects = True
                                        break
                            if poly_intersects:
                                affected.add(b["block_id"])

        for b_id in affected:
            if b_id in frozen:
                del frozen[b_id]

        # 2. Constraint Propagation (Ripple Effect)
        changed = True
        while changed:
            changed = False
            new_affected = set()
            
            for a_id in affected:
                a_block = next((b for b in self.initial_schedule if b["block_id"] == a_id), None)
                if not a_block:
                    continue
                    
                if event_type == "TEMPORAL_SHIFT" and event.get("block_id") == a_id:
                    a_entry = event.get("new_release_time", a_block["entry_time"])
                    a_exit = event.get("new_due_date", a_block["exit_time"])
                else:
                    a_entry = a_block["entry_time"]
                    a_exit = a_block["exit_time"]
                    
                a_shape = self.shape_cacher.get_shape(a_block['block_id'], a_block['orient_idx'])
                a_xmin = a_shape['bbox'][0] + a_block['x']
                a_ymin = a_shape['bbox'][1] + a_block['y']
                a_xmax = a_shape['bbox'][2] + a_block['x']
                a_ymax = a_shape['bbox'][3] + a_block['y']
                a_box = box(a_xmin, a_ymin, a_xmax, a_ymax)
                
                for f_id, f_block in list(frozen.items()):
                    if a_block.get("bay_id") != f_block.get("bay_id"):
                        continue
                    if not (f_block["exit_time"] <= a_entry or f_block["entry_time"] >= a_exit):
                        f_shape = self.shape_cacher.get_shape(f_block['block_id'], f_block['orient_idx'])
                        f_xmin = f_shape['bbox'][0] + f_block['x']
                        f_ymin = f_shape['bbox'][1] + f_block['y']
                        f_xmax = f_shape['bbox'][2] + f_block['x']
                        f_ymax = f_shape['bbox'][3] + f_block['y']
                        f_box = box(f_xmin, f_ymin, f_xmax, f_ymax)
                        
                        if a_box.intersects(f_box):
                            # Precise polygon overlap check
                            poly_intersects = False
                            for ak, a_poly in enumerate(a_shape['polygons']):
                                if a_poly is None: continue
                                trans_a = affinity.translate(a_poly, xoff=a_block['x'], yoff=a_block['y'])
                                for fk, f_poly in enumerate(f_shape['polygons']):
                                    if f_poly is None: continue
                                    # Since they are in the feasible schedule, they only entangle if they overlap at some layer
                                    # But wait, we just check ANY layer overlap (like getting Spatial Conflicts did)
                                    trans_f = affinity.translate(f_poly, xoff=f_block['x'], yoff=f_block['y'])
                                    if trans_a.intersects(trans_f):
                                        poly_intersects = True
                                        break
                                if poly_intersects:
                                    break
                            if poly_intersects:
                                new_affected.add(f_id)
            
            if new_affected:
                affected.update(new_affected)
                for f_id in new_affected:
                    del frozen[f_id]
                changed = True
                
        # 3. Termination
        return affected, set(frozen.keys())
