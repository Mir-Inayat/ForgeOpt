import subprocess

print("=== RUNNING SANITY CHECK (P6, seed 13, 120s, UCB1) ===")
cmd = ["python", "main.py", "--problem", "../../train/prob_18.json", "--seed", "13", "--time-limit", "120", "--no-auto-dispatch", "--no-bandit-asymmetric-prior", "--no-legacy-repair-override"]
res = subprocess.run(cmd, capture_output=True, text=True)

print("\n=== STDOUT TAIL ===")
lines = res.stdout.splitlines()
for line in lines[-20:]:
    print(line)

print("\n=== PARSED HARNESS VALUES ===")
score = None
iters = None
dispatch = "UNKNOWN"
override_count = 0
override_iters = []

for line in res.stdout.splitlines():
    if line.startswith("FINAL_SCORE:"):
        score = float(line.split(":", 1)[1].strip())
    elif line.startswith("TOTAL_ITERS:"):
        iters = int(line.split(":", 1)[1].strip())
    elif line.startswith("[DISPATCH]"):
        msg = line.split(":", 1)[1].strip()
        if "Legacy" in msg:
            dispatch = "LEGACY"
        elif "UCB1" in msg:
            dispatch = "UCB1_OPTC"
    elif line.startswith("REGRET2_OVERRIDE_TRIGGER_COUNT:"):
        override_count = int(line.split(":", 1)[1].strip())
    elif line.startswith("REGRET2_OVERRIDE_TRIGGER_ITERS:"):
        val = line.split(":", 1)[1].strip()
        if val:
            override_iters = [int(x) for x in val.split(",")]

# Since we used --no-auto-dispatch, dispatch might stay UNKNOWN if no dispatch line printed
print({
    "score": score,
    "iters": iters,
    "dispatch": dispatch,
    "override_count": override_count,
    "override_iters": override_iters
})
