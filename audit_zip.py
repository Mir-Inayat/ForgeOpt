import zipfile
import sys
import os

zip_path = "solution_benders.zip"
if not os.path.exists(zip_path):
    print("No zip found.")
    sys.exit(0)

with zipfile.ZipFile(zip_path, 'r') as zf:
    bad_files = []
    print("Files in zip:")
    for f in zf.namelist():
        print("  " + f)
        if "__pycache__" in f or f.endswith(".pyc"):
            bad_files.append(f)
            
    if bad_files:
        print(f"\nERROR: Found {len(bad_files)} forbidden files/folders in zip!")
        for b in bad_files:
            print("  " + b)
        sys.exit(1)
        
    print("\nZip is CLEAN. No __pycache__ or .pyc found.")
