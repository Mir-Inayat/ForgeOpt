"""§4 — Downstream Consumer Audit: Extract every prob_info attribute access."""
import ast, sys, os

TARGET_FILES = [
    'ogc2026/baseline/sequence_packer.py',
    'ogc2026/baseline/geometry_oracle.py',
    'ogc2026/baseline/alns_optimizer.py',
    'ogc2026/baseline/hybrid_engine.py',
    'ogc2026/baseline/myalgorithm.py',
    'ogc2026/baseline/baseline_greedy.py',
    'ogc2026/baseline/scheduling_agent.py',
]

BLOCK_KEYS_FROM_TRAIN = {'release_time', 'due_date', 'processing_time', 'workload', 'bay_preferences', 'shape'}
BAY_KEYS_FROM_TRAIN = {'width', 'height'}
WEIGHT_KEYS_FROM_TRAIN = {'w1', 'w2', 'w3'}
TOP_KEYS_FROM_TRAIN = {'name', 'bays', 'blocks', 'weights'}

for filepath in TARGET_FILES:
    if not os.path.exists(filepath):
        print(f"SKIP: {filepath} not found")
        continue
    
    with open(filepath, 'r') as f:
        content = f.read()
    
    basename = os.path.basename(filepath)
    print(f"\n{'='*60}")
    print(f"  {basename}")
    print(f"{'='*60}")
    
    # Find all string literal subscript accesses (e.g., x["key"], x['key'])
    lines = content.split('\n')
    accesses = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith('#'):
            continue
        # Find all ["..."] and ['...'] accesses
        import re
        for m in re.finditer(r'\[[\"\'](\w+)[\"\']\]', line):
            key = m.group(1)
            context = line.strip()
            accesses.append((i+1, key, context))
    
    # Group by key
    from collections import defaultdict
    key_lines = defaultdict(list)
    for lineno, key, ctx in accesses:
        key_lines[key].append((lineno, ctx))
    
    for key in sorted(key_lines.keys()):
        hits = key_lines[key]
        # Classify
        if key in BLOCK_KEYS_FROM_TRAIN:
            status = "BLOCK_FIELD OK"
        elif key in BAY_KEYS_FROM_TRAIN:
            status = "BAY_FIELD OK"
        elif key in WEIGHT_KEYS_FROM_TRAIN:
            status = "WEIGHT_FIELD OK"
        elif key in TOP_KEYS_FROM_TRAIN:
            status = "TOP_LEVEL OK"
        else:
            status = "!! NOT IN TRAINING SCHEMA"
        
        print(f"\n  [{status}] \"{key}\" ({len(hits)} refs)")
        for lineno, ctx in hits[:3]:  # Show first 3
            print(f"    L{lineno}: {ctx[:100]}")
        if len(hits) > 3:
            print(f"    ... and {len(hits)-3} more")
