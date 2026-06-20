import zipfile
import os

target_dir = os.path.join('ogc2026', 'baseline')
zip_path = "solution_benders.zip"

if os.path.exists(zip_path):
    os.remove(zip_path)

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
    for root, dirs, files in os.walk(target_dir):
        # Skip __pycache__
        if '__pycache__' in root:
            continue
            
        for file in files:
            if file.endswith('.pyc') or file.endswith('.zip') or file.endswith('.log') or file.startswith('out') or file.startswith('profile'):
                continue
                
            file_path = os.path.join(root, file)
            arcname = os.path.relpath(file_path, target_dir)
            zf.write(file_path, arcname)

print("Clean zip created successfully.")
