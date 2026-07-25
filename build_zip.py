import zipfile, os, hashlib
essential = ['myalgorithm.py','alns_optimizer.py','alns_bandit.py','hybrid_engine.py','sequence_packer.py','micro_sa.py','geometry_oracle.py','scheduling_agent.py','baseline_greedy.py','utils.py']
z = zipfile.ZipFile('solution_v23_final.zip','w',zipfile.ZIP_DEFLATED)
for f in essential:
    z.write(os.path.join('ogc2026','baseline',f), f)
z.close()

z = zipfile.ZipFile('solution_v23_final.zip', 'r')
all_ok = True
for f in essential:
    zh = hashlib.md5(z.read(f)).hexdigest()[:8]
    with open(os.path.join('ogc2026','baseline',f), 'rb') as fp:
        dh = hashlib.md5(fp.read()).hexdigest()[:8]
    match = "OK" if zh == dh else "MISMATCH"
    if zh != dh:
        all_ok = False
    print(f"{f}: {match} ({zh})")
z.close()
print(f"\nAll match: {all_ok}")
