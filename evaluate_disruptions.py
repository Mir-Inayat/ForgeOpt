import time
import json
import random
import sys
import os

from prometheus_client import start_http_server, Summary, Gauge

sys.path.append(os.path.abspath("forgeopt-core"))

from geometry_oracle import ShapeCacher
from blast_radius import BlastRadiusCalculator
from warm_start_alns import WarmStartALNS

# Prometheus Metrics
REPAIR_LATENCY = Summary('solver_repair_latency_seconds', 'Time spent repairing the schedule')
CHURN_METRIC = Gauge('solver_schedule_churn', 'Total churn penalty of the repaired schedule')
TARDINESS_METRIC = Gauge('solver_schedule_tardiness', 'Total tardiness of the repaired schedule')

def generate_mock_data():
    bay_width = 100
    bay_height = 100
    
    # Mock blocks data for ShapeCacher
    blocks_data = [
        {
            "block_id": 0,
            "shape": [
                {"layers": [[[0,0], [10,0], [10,10], [0,10]]]}
            ],
            "due_date": 10,
            "release_time": 0
        },
        {
            "block_id": 1,
            "shape": [
                {"layers": [[[0,0], [15,0], [15,15], [0,15]]]}
            ],
            "due_date": 15,
            "release_time": 5
        },
        {
            "block_id": 2,
            "shape": [
                {"layers": [[[0,0], [20,0], [20,20], [0,20]]]}
            ],
            "due_date": 20,
            "release_time": 10
        },
        {
            "block_id": 3,
            "shape": [
                {"layers": [[[0,0], [10,0], [10,20], [0,20]]]}
            ],
            "due_date": 25,
            "release_time": 5
        }
    ]
    
    # Initialize ShapeCacher
    shape_cacher = ShapeCacher(blocks_data)
    
    initial_schedule = [
        {"block_id": 0, "x": 10, "y": 10, "orient_idx": 0, "entry_time": 0, "exit_time": 10, "crane_id": "C1", "bay_id": 0},
        {"block_id": 1, "x": 30, "y": 30, "orient_idx": 0, "entry_time": 5, "exit_time": 15, "crane_id": "C1", "bay_id": 0},
        {"block_id": 2, "x": 50, "y": 50, "orient_idx": 0, "entry_time": 10, "exit_time": 20, "crane_id": "C2", "bay_id": 0},
    ]
    
    return bay_width, bay_height, shape_cacher, initial_schedule

def compute_tardiness(original, new):
    tardiness = 0
    orig_dict = {b["block_id"]: b for b in original}
    for b in new:
        if b["block_id"] in orig_dict:
            tardiness += max(0, b["exit_time"] - orig_dict[b["block_id"]]["exit_time"])
        else:
            tardiness += 0 
    return tardiness

def run_scenarios():
    bay_width, bay_height, shape_cacher, initial_schedule = generate_mock_data()
    
    scenarios = [
        {
            "name": "Resource Outage", 
            "event": {"event_type": "RESOURCE_OUTAGE", "bay_id": 0, "crane_id": "C1", "start_time": 2, "end_time": 12}
        },
        {
            "name": "Dynamic Injection", 
            "event": {"event_type": "DYNAMIC_INJECTION", "block": {"block_id": 3, "release_time": 5, "due_date": 25}}
        },
        {
            "name": "Temporal Shift", 
            "event": {"event_type": "TEMPORAL_SHIFT", "block_id": 1, "new_release_time": 8, "new_due_date": 18}
        },
        {
            "name": "Spatial Throttling", 
            "event": {"event_type": "SPATIAL_THROTTLING", "bay_id": 0, "x_min": 20, "y_min": 20, "x_max": 40, "y_max": 40, "start_time": 0, "end_time": 20}
        }
    ]
    
    results = []
    
    for scenario in scenarios:
        print(f"Running scenario: {scenario['name']}")
        event = scenario["event"]
        
        brc = BlastRadiusCalculator(bay_width, bay_height, shape_cacher, initial_schedule)
        alns = WarmStartALNS(bay_width, bay_height, shape_cacher, initial_schedule, brc)
        
        start_time = time.time()
        with REPAIR_LATENCY.time():
            best_solution, churn = alns.repair_schedule(event, max_iterations=100)
        latency = time.time() - start_time
        
        if best_solution is not None:
            tardiness = compute_tardiness(initial_schedule, best_solution)
        else:
            tardiness = float('inf')
            churn = float('inf')
            
        # Record metrics
        CHURN_METRIC.set(churn if churn != float('inf') else -1)
        TARDINESS_METRIC.set(tardiness if tardiness != float('inf') else -1)
        
        results.append({
            "scenario": scenario["name"],
            "latency": latency,
            "tardiness": tardiness,
            "churn": churn
        })
        
        print(f"Results for {scenario['name']}: Latency={latency:.4f}s, Tardiness={tardiness}, Churn={churn}")
    
    # Pareto frontier calculation (lower is better for all: Latency, Tardiness, Churn)
    pareto_frontier = []
    for i, r1 in enumerate(results):
        dominated = False
        for j, r2 in enumerate(results):
            if i == j: continue
            # r2 dominates r1 if it's better or equal in all, and strictly better in at least one
            if (r2['latency'] <= r1['latency'] and 
                r2['tardiness'] <= r1['tardiness'] and 
                r2['churn'] <= r1['churn'] and
                (r2['latency'] < r1['latency'] or 
                 r2['tardiness'] < r1['tardiness'] or 
                 r2['churn'] < r1['churn'])):
                dominated = True
                break
        if not dominated:
            pareto_frontier.append(r1)
            
    # Ensure metrics directory exists
    os.makedirs("metrics", exist_ok=True)
    with open("metrics/pareto_data.json", "w") as f:
        json.dump({"all_results": results, "pareto_frontier": pareto_frontier}, f, indent=4)
        
    # Also save a simple CSV
    with open("metrics/pareto_frontier.csv", "w") as f:
        f.write("Scenario,Latency,Tardiness,Churn,IsPareto\n")
        pareto_scenarios = {p['scenario'] for p in pareto_frontier}
        for r in results:
            is_pareto = r['scenario'] in pareto_scenarios
            f.write(f"{r['scenario']},{r['latency']},{r['tardiness']},{r['churn']},{is_pareto}\n")
            
    print("Metrics written to metrics/")
        
    return results

if __name__ == "__main__":
    # Start up the server to expose the metrics.
    start_http_server(8000)
    print("Prometheus metrics server started on port 8000")
    
    run_scenarios()
    
    # Run briefly so a scraper could fetch metrics
    time.sleep(2)
