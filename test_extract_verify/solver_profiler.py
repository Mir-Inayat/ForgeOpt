import os
import time
import json

def is_enabled():
    return os.environ.get("OGC_PROFILE", "0") in ("1", "true", "True")


class Profiler:
    def __init__(self):
        self.reset()

    def reset(self):
        self.timers = {}
        self.timer_starts = {}
        self.counters = {
            "geom_get_conflicts_calls": 0,
            "geom_candidates_generated": 0,
            "geom_candidates_rejected_bay_bounds": 0,
            "geom_candidates_rejected_aabb": 0,
            "geom_exact_polygon_checks": 0,
            "geom_exact_polygon_accepts": 0,
            "geom_strtree_rebuilds": 0,
            "alns_iterations": 0,
            "alns_accepted_moves": 0,
            "alns_improving_moves": 0,
            "alns_null_moves": 0,
        }
        self.operator_stats = {}
        self.best_improvement_timeline = []

    def start_timer(self, name: str):
        if not is_enabled():
            return
        self.timer_starts[name] = time.perf_counter()

    def stop_timer(self, name: str):
        if not is_enabled():
            return
        start = self.timer_starts.pop(name, None)
        if start is not None:
            self.timers[name] = self.timers.get(name, 0.0) + (time.perf_counter() - start)

    def inc_counter(self, name: str, value: int = 1):
        if not is_enabled():
            return
        self.counters[name] = self.counters.get(name, 0) + value

    def record_operator_usage(self, d_op: int, r_op: int, accepted: bool, improved: bool):
        if not is_enabled():
            return
        key = f"d{d_op}_r{r_op}"
        if key not in self.operator_stats:
            self.operator_stats[key] = {"calls": 0, "accepted": 0, "improved": 0}
        self.operator_stats[key]["calls"] += 1
        if accepted:
            self.operator_stats[key]["accepted"] += 1
        if improved:
            self.operator_stats[key]["improved"] += 1

    def record_improvement(self, iteration: int, score: float, elapsed: float):
        if not is_enabled():
            return
        self.best_improvement_timeline.append({
            "iter": iteration,
            "score": score,
            "elapsed": elapsed
        })

    def export_dict(self):
        return {
            "timers": self.timers,
            "counters": self.counters,
            "operator_stats": self.operator_stats,
            "best_improvement_timeline": self.best_improvement_timeline,
        }

    def dump_json(self, filepath: str):
        if not is_enabled():
            return
        dirname = os.path.dirname(filepath)
        if dirname:
            os.makedirs(dirname, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.export_dict(), f, indent=2)



PROFILER = Profiler()
