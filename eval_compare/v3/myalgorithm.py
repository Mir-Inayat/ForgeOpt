import time
from alns_optimizer import ALNSOptimizer

def _build_operations(assignments: list[dict]) -> dict:
    buckets = {}
    for a in assignments:
        t_entry = int(a["entry_time"])
        t_exit  = int(a["exit_time"])
        bid     = a["block_id"]
        bay     = a["bay_id"]
        buckets.setdefault(t_exit,  []).append((0, "EXIT",  bid, bay, None,    None,    None))
        buckets.setdefault(t_entry, []).append((1, "ENTRY", bid, bay, a["x"], a["y"], a["orient_idx"]))

    operations = {}
    for t in sorted(buckets):
        ops = sorted(buckets[t], key=lambda x: (x[0], x[2]))
        result = []
        for _, kind, bid, bay, x, y, orient_idx in ops:
            op = {"type": kind, "block_id": bid, "bay_id": bay}
            if kind == "ENTRY":
                op["x"] = x
                op["y"] = y
                op["orient_idx"] = orient_idx
            result.append(op)
        operations[str(t)] = result
    return operations

def algorithm(prob_info, timelimit=60):
    t_start = time.time()
    
    # We leave 1.5 seconds as padding for Python overhead and pool cleanup
    safe_time_limit = timelimit - 1.5 
    
    optimizer = ALNSOptimizer(prob_info)
    best_score, assignments = optimizer.optimize(time_limit=safe_time_limit)
    
    return {"operations": _build_operations(assignments)}