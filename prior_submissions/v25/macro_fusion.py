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

def fuse_blocks(prob_info, target_n=150):
    bays = prob_info["bays"]
    blocks = copy.deepcopy(prob_info["blocks"])
    
    # Assign original block_id to each block so we can track them
    for i, b in enumerate(blocks):
        b["_id"] = i

    fusion_map = {} # macro_id -> { orient_idx: [ {sub_id: A, dx: ..., dy: ...}, ... ] }
    
    while len(blocks) > target_n:
        made_fusion = False
        new_blocks = []
        
        # Sort all current blocks by release time
        blocks.sort(key=lambda b: b["release_time"])
        
        i = 0
        while i < len(blocks):
            if i + 1 >= len(blocks):
                new_blocks.append(blocks[i])
                i += 1
                continue
            
            A = blocks[i]
            B = blocks[i+1]
            
            # Add the bay preference scores element-wise
            prefs = [A["bay_preferences"][k] + B["bay_preferences"][k] for k in range(len(bays))]
            
            min_bay_w = min(bay["width"] for bay in bays)
            min_bay_h = min(bay["height"] for bay in bays)
                
                # Check if we can fuse A and B across ALL orientations
            valid_fusion = True
            orient_fusions = []
            for o in range(8):
                if o >= len(A["shape"]) or o >= len(B["shape"]):
                    valid_fusion = False
                    break
                    
                min_xA, min_yA, max_xA, max_yA = get_bbox(A, o)
                min_xB, min_yB, max_xB, max_yB = get_bbox(B, o)
                
                dxA = math.ceil(-min_xA)
                dyA = math.ceil(-min_yA)
                wA = math.ceil(dxA + max_xA)
                hA = math.ceil(dyA + max_yA)
                
                dxB = math.ceil(-min_xB)
                dyB = math.ceil(-min_yB)
                wB = math.ceil(dxB + max_xB)
                hB = math.ceil(dyB + max_yB)
                
                # Try X-axis stack
                w_X = wA + wB
                h_X = max(hA, hB)
                
                # Try Y-axis stack
                w_Y = max(wA, wB)
                h_Y = hA + hB
                
                if w_X <= min_bay_w and h_X <= min_bay_h:
                    orient_fusions.append({
                        "type": "X",
                        "w": w_X, "h": h_X,
                        "dxA": dxA, "dyA": dyA,
                        "dxB": wA + dxB, "dyB": dyB
                    })
                elif w_Y <= min_bay_w and h_Y <= min_bay_h:
                    orient_fusions.append({
                        "type": "Y",
                        "w": w_Y, "h": h_Y,
                        "dxA": dxA, "dyA": dyA,
                        "dxB": dxB, "dyB": hA + dyB
                    })
                else:
                    valid_fusion = False
                    break
                    
            if valid_fusion:
                # Create Macro Block M
                M = {
                    "_id": f"M_{A['_id']}_{B['_id']}",
                    "release_time": max(A["release_time"], B["release_time"]),
                    "due_date": min(A["due_date"], B["due_date"]),
                    "processing_time": max(A["processing_time"], B["processing_time"]),
                    "workload": A["workload"] + B["workload"],
                    "bay_preferences": prefs,
                    "shape": []
                }
                
                # Map for unpacking
                M_map = {}
                
                for o in range(8):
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
                    
                    M_map[o] = [
                        {"sub_id": A["_id"], "dx": finfo["dxA"], "dy": finfo["dyA"]},
                        {"sub_id": B["_id"], "dx": finfo["dxB"], "dy": finfo["dyB"]}
                    ]
                    
                fusion_map[M["_id"]] = M_map
                new_blocks.append(M)
                made_fusion = True
                i += 2
            else:
                new_blocks.append(blocks[i])
                i += 1
                
        blocks = new_blocks
        if not made_fusion:
            break # Can't reduce further
            
    # Finalize blocks (remove string _ids and set actual index)
    final_blocks = []
    final_fusion_map = {}
    
    # We need a master mapping: final_id -> list of original blocks
    # A recursive function to flatten the fusion tree
    def flatten_fusion(current_id, current_orient, current_dx, current_dy):
        # If current_id is an original int
        if isinstance(current_id, int):
            return [{"id": current_id, "dx": current_dx, "dy": current_dy}]
            
        # It's a macro string ID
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
        # Master map maps Macro block index AND orientation to all its original sub-blocks!
        master_unpack_map[i] = {}
        for o in range(8):
            master_unpack_map[i][o] = flatten_fusion(b_id, o, 0.0, 0.0)

        final_blocks.append({
            "release_time": b["release_time"],
            "due_date": b["due_date"],
            "processing_time": b["processing_time"],
            "workload": b["workload"],
            "bay_preferences": b["bay_preferences"],
            "shape": b["shape"]
        })
        
    macro_prob = {
        "name": prob_info["name"] + "_macro",
        "bays": prob_info["bays"],
        "blocks": final_blocks,
        "weights": prob_info.get("weights", {})
    }
    
    return macro_prob, master_unpack_map

def unpack_blocks(macro_operations_dict, master_unpack_map):
    # operations_dict: {"operations": {"time_str": [op1, op2...]}}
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
