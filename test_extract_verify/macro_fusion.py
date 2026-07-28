import copy
import math

def get_bbox(block, orient_idx):
    orient = block["shape"][orient_idx]
    layers = orient["layers"]
    ref_x, ref_y = layers[0][0]
    xs = []
    ys = []
    for l in layers:
        if not l: continue
        for v in l:
            xs.append(v[0] - ref_x)
            ys.append(v[1] - ref_y)
    if not xs:
        return 0.0, 0.0, 1.0, 1.0
    return min(xs), min(ys), max(xs), max(ys)

def _block_int_dims(block, orient_idx):
    """Return (width, height) of block at orient_idx using integer-ceiled geometry."""
    min_x, min_y, max_x, max_y = get_bbox(block, orient_idx)
    dx = math.ceil(-min_x)
    dy = math.ceil(-min_y)
    w = math.ceil(dx + max_x)
    h = math.ceil(dy + max_y)
    return w, h, dx, dy

def _try_fuse_orient(wA, hA, dxA, dyA, wB, hB, dxB, dyB, max_bay_w, max_bay_h):
    """Try X-stack then Y-stack. Return fusion info dict or None."""
    # Try X-axis stack
    w_X = wA + wB
    h_X = max(hA, hB)
    if w_X <= max_bay_w and h_X <= max_bay_h:
        return {
            "type": "X",
            "w": w_X, "h": h_X,
            "dxA": dxA, "dyA": dyA,
            "dxB": wA + dxB, "dyB": dyB
        }
    # Try Y-axis stack
    w_Y = max(wA, wB)
    h_Y = hA + hB
    if w_Y <= max_bay_w and h_Y <= max_bay_h:
        return {
            "type": "Y",
            "w": w_Y, "h": h_Y,
            "dxA": dxA, "dyA": dyA,
            "dxB": dxB, "dyB": hA + dyB
        }
    return None

def _compute_pair_compatibility(A, B, bays):
    """
    Check if blocks A and B can be fused.
    Uses best-fit bay matching: the fused block must fit in at least one bay.
    Allows orientation truncation: fusion only needs to work for orientations
    that both blocks share.
    
    Returns (orient_fusions, valid_bay_mask, n_valid_orients) or None if infeasible.
    """
    n_orients = min(len(A["shape"]), len(B["shape"]))
    if n_orients == 0:
        return None
    
    # For each orientation, find the best bay that can hold the fused pair
    orient_fusions = []
    # Track which bays can hold the fused block (intersection across all orients)
    bay_fits_all = [True] * len(bays)
    
    for o in range(n_orients):
        wA, hA, dxA, dyA = _block_int_dims(A, o)
        wB, hB, dxB, dyB = _block_int_dims(B, o)
        
        # Try fitting in any bay
        best_fusion = None
        bay_fits_this = [False] * len(bays)
        
        for bi, bay in enumerate(bays):
            bw, bh = bay["width"], bay["height"]
            finfo = _try_fuse_orient(wA, hA, dxA, dyA, wB, hB, dxB, dyB, bw, bh)
            if finfo is not None:
                bay_fits_this[bi] = True
                if best_fusion is None:
                    best_fusion = finfo
        
        if best_fusion is None:
            # This orientation can't fuse in any bay — skip this orient
            orient_fusions.append(None)
        else:
            orient_fusions.append(best_fusion)
        
        # Update bay mask: a bay must fit ALL valid orientations
        for bi in range(len(bays)):
            if not bay_fits_this[bi]:
                bay_fits_all[bi] = False
    
    # Count valid orientations
    valid_orients = [i for i, f in enumerate(orient_fusions) if f is not None]
    
    if len(valid_orients) == 0:
        return None
    
    # At least one bay must fit all valid orientations
    if not any(bay_fits_all):
        return None
    
    return orient_fusions, bay_fits_all, valid_orients

def fuse_blocks(prob_info, target_n=150):
    bays = prob_info["bays"]
    blocks = copy.deepcopy(prob_info["blocks"])
    
    # Assign original block_id to each block so we can track them
    for i, b in enumerate(blocks):
        b["_id"] = i

    fusion_map = {}  # macro_id -> { orient_idx: [ {sub_id, dx, dy}, ... ] }
    
    iteration = 0
    while len(blocks) > target_n:
        iteration += 1
        made_fusion = False
        
        # Sort by release time
        blocks.sort(key=lambda b: b["release_time"])
        
        # Greedy best-pair matching
        # Score each candidate pair: prefer similar release times and small combined area
        n = len(blocks)
        used = [False] * n
        new_blocks = []
        
        # Build candidate pairs with scores
        pairs = []
        for i in range(n):
            if used[i]:
                continue
            for j in range(i + 1, min(i + 20, n)):  # Look at nearest 20 neighbors by release time
                if used[j]:
                    continue
                result = _compute_pair_compatibility(blocks[i], blocks[j], bays)
                if result is not None:
                    orient_fusions, bay_fits, valid_orients = result
                    # Score: prefer pairs with more valid orientations and similar release times
                    time_diff = abs(blocks[i]["release_time"] - blocks[j]["release_time"])
                    score = len(valid_orients) * 100 - time_diff
                    pairs.append((score, i, j, orient_fusions, bay_fits, valid_orients))
        
        # Sort by score descending (best pairs first)
        pairs.sort(key=lambda x: x[0], reverse=True)
        
        for score, i, j, orient_fusions, bay_fits, valid_orients in pairs:
            if used[i] or used[j]:
                continue
            if len(blocks) - sum(1 for u in used if u) // 2 <= target_n:
                break  # Already reached target
                
            A = blocks[i]
            B = blocks[j]
            
            # Build fused bay_preferences and pref_offset
            prefs = []
            
            # Extract offsets, defaulting to max(prefs) for non-macro blocks
            A_offset = A["bay_preferences"][-1] if len(A["bay_preferences"]) > len(bays) else max(A["bay_preferences"])
            B_offset = B["bay_preferences"][-1] if len(B["bay_preferences"]) > len(bays) else max(B["bay_preferences"])
            M_pref_offset = A_offset + B_offset
            
            for k in range(len(bays)):
                # We no longer zero out preferences for invalid bays.
                # Physical constraints are handled by the Shape geometry checks.
                prefs.append(A["bay_preferences"][k] + B["bay_preferences"][k])
            
            # Append M_pref_offset as a dummy element at the end of the list!
            # This forces max(prefs) == M_pref_offset in pristine utils.py
            prefs.append(M_pref_offset)
            
            # Create Macro Block M
            n_valid = len(valid_orients)
            M = {
                "_id": f"M_{A['_id']}_{B['_id']}",
                "release_time": max(A["release_time"], B["release_time"]),
                "due_date": min(A["due_date"], B["due_date"]),
                "processing_time": max(A["processing_time"], B["processing_time"]),
                "workload": A["workload"] + B["workload"],
                "bay_preferences": prefs,
                "shape": [],
                "sub_block_due_dates": A.get("sub_block_due_dates", [A["due_date"]]) + B.get("sub_block_due_dates", [B["due_date"]])
                # Verified unweighted per Z1.7 audit. Matches portal utils.py:593.
            }
            
            M_map = {}
            
            for o in valid_orients:
                finfo = orient_fusions[o]
                w = finfo["w"]
                h = finfo["h"]
                
                num_layers = max(len(A["shape"][o]["layers"]), len(B["shape"][o]["layers"]))
                rect_poly = [[0.0, 0.0], [w, 0.0], [w, h], [0.0, h]]
                
                M_shape_orient = {
                    "orientation": o,
                    "layers": [rect_poly for _ in range(num_layers)]
                }
                M["shape"].append(M_shape_orient)
                
                # Map uses the INDEX in M["shape"], not the original orientation number
                shape_idx = len(M["shape"]) - 1
                M_map[shape_idx] = [
                    {"sub_id": A["_id"], "dx": finfo["dxA"], "dy": finfo["dyA"]},
                    {"sub_id": B["_id"], "dx": finfo["dxB"], "dy": finfo["dyB"]}
                ]
            
            fusion_map[M["_id"]] = M_map
            used[i] = True
            used[j] = True
            new_blocks.append(M)
            made_fusion = True
        
        # Add unfused blocks
        for i in range(n):
            if not used[i]:
                new_blocks.append(blocks[i])
        
        blocks = new_blocks
        if not made_fusion:
            break  # Can't reduce further
            
    # Finalize blocks (remove string _ids and set actual index)
    def flatten_fusion(current_id, current_orient, current_dx, current_dy):
        if isinstance(current_id, int):
            return [{"id": current_id, "dx": current_dx, "dy": current_dy}]
            
        f_map = fusion_map[current_id][current_orient]
        results = []
        for sub in f_map:
            sub_id = sub["sub_id"]
            sub_dx = sub["dx"]
            sub_dy = sub["dy"]
            results.extend(flatten_fusion(sub_id, current_orient, current_dx + sub_dx, current_dy + sub_dy))
        return results

    master_unpack_map = {}

    for i, b in enumerate(blocks):
        b_id = b["_id"]
        master_unpack_map[i] = {}
        n_orients = len(b["shape"])
        for o in range(n_orients):
            master_unpack_map[i][o] = flatten_fusion(b_id, o, 0.0, 0.0)

        
    final_blocks = []
    for b in blocks:
        b_dict = {
            "release_time": b["release_time"],
            "due_date": b["due_date"],
            "processing_time": b["processing_time"],
            "workload": b["workload"],
            "bay_preferences": b["bay_preferences"],
            "shape": b["shape"],
            "sub_block_due_dates": b.get("sub_block_due_dates", [b["due_date"]])
        }
        final_blocks.append(b_dict)
        
    macro_prob = {
        "name": prob_info["name"] + "_macro",
        "bays": prob_info["bays"],
        "blocks": final_blocks,
        "weights": prob_info.get("weights", {})
    }
    
    return macro_prob, master_unpack_map

def unpack_blocks(macro_operations_dict, master_unpack_map):
    unpacked_ops = {}
    
    for t_str, ops in macro_operations_dict["operations"].items():
        if t_str not in unpacked_ops:
            unpacked_ops[t_str] = []
            
        for op in ops:
            if op["type"] == "EXIT":
                m_id = op["block_id"]
                subs = master_unpack_map[m_id][0]
                for sub in subs:
                    new_op = op.copy()
                    new_op["block_id"] = sub["id"]
                    unpacked_ops[t_str].append(new_op)
            elif op["type"] == "ENTRY":
                m_id = op["block_id"]
                ori = op["orient_idx"]
                subs = master_unpack_map[m_id][ori]
                for sub in subs:
                    new_op = op.copy()
                    new_op["block_id"] = sub["id"]
                    new_op["x"] = op["x"] + sub["dx"]
                    new_op["y"] = op["y"] + sub["dy"]
                    unpacked_ops[t_str].append(new_op)
                    
    return {"operations": unpacked_ops}
