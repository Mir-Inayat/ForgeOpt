import zipfile
import os

target_dir = os.path.join('ogc2026', 'baseline')
zip_path = "solution_benders_v13.zip"

if os.path.exists(zip_path):
    os.remove(zip_path)

# Files to include in the zip
INCLUDE_FILES = {
    'myalgorithm.py',
    'hybrid_engine.py',
    'baseline_greedy.py',
    'geometry_oracle.py',
    'scheduling_agent.py',
    'micro_sa.py',
    'sequence_packer.py',
    'alns_optimizer.py',
    'benders_master.py',
    'benders_sub.py',
    'utils.py',
    'README.txt',
}

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(target_dir):
        # Skip __pycache__
        if '__pycache__' in root:
            continue
            
        for file in files:
            if file in INCLUDE_FILES:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, target_dir)
                zf.write(file_path, arcname)
                print(f"  Added: {arcname}")

print(f"\nClean zip created: {zip_path}")

# Audit
print("\n--- ZIP AUDIT ---")
with zipfile.ZipFile(zip_path, 'r') as zf:
    bad_files = []
    for f in zf.namelist():
        print(f"  {f}")
        if "__pycache__" in f or f.endswith(".pyc"):
            bad_files.append(f)
    
    if bad_files:
        print(f"\nERROR: Found {len(bad_files)} forbidden files!")
        for b in bad_files:
            print(f"  {b}")
    else:
        print(f"\n✓ ZIP IS CLEAN ({len(zf.namelist())} files, no forbidden content)")
