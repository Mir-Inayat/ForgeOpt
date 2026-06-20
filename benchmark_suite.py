import subprocess
import re
import sys
import os

files = [
    ("train/prob_1.json", 60),
    ("train/prob_12.json", 60),
    ("train2/prob_36.json", 120),
    ("train2/prob_37.json", 120),
    ("train2/prob_40.json", 120)
]

print("Starting Benchmark Suite...")
print("| File | Status | Total Objective | Z1 (Tardiness) | Z2 (Imbalance) | Z3 (Preference) | Iters |")
print("|---|---|---|---|---|---|---|")

for filepath, tlimit in files:
    if not os.path.exists(filepath):
        # Fallback if we are in baseline folder
        filepath = f"../../{filepath}"
        
    cmd = ["python", "-u", "evaluator.py", filepath, str(tlimit)]
    try:
        # Give it a bit of padding over the limit
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=tlimit + 15)
        out = result.stdout
        err = result.stderr
        
        status = "FAIL/UNKNOWN"
        obj = "N/A"
        z1 = "N/A"
        z2 = "N/A"
        z3 = "N/A"
        iters = "N/A"
        
        if "Result: PASS" in out:
            status = "PASS"
        elif "INFEASIBLE" in out or "Result: FAIL" in out:
            status = "INFEASIBLE"
            
        # Parse objective
        m_obj = re.search(r"Objective Value:\s*([\d\.]+)", out)
        if m_obj:
            obj = m_obj.group(1)
            
        m_z1 = re.search(r"Tardiness \(obj1\):\s*([\d\.]+)", out)
        if m_z1: z1 = m_z1.group(1)
        
        m_z2 = re.search(r"Workload Imbalance \(obj2\):\s*([\d\.]+)", out)
        if m_z2: z2 = m_z2.group(1)
        
        m_z3 = re.search(r"Preference Penalty \(obj3\):\s*([\d\.]+)", out)
        if m_z3: z3 = m_z3.group(1)
        
        m_iters = re.search(r"Iterations:\s*(\d+)", out)
        if m_iters: iters = m_iters.group(1)
        
        print(f"| {os.path.basename(filepath)} | {status} | {obj} | {z1} | {z2} | {z3} | {iters} |")
        
    except subprocess.TimeoutExpired:
        print(f"| {os.path.basename(filepath)} | TIMEOUT | N/A | N/A | N/A | N/A | N/A |")
    except Exception as e:
        print(f"| {os.path.basename(filepath)} | ERROR | {str(e)} | N/A | N/A | N/A | N/A |")

print("Benchmark Suite Complete.")
