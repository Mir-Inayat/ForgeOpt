import json
import os

transcript_path = r"C:\Users\inayat\.gemini\antigravity-ide\brain\ff277df0-8153-463f-ab7e-676fcc8d0e6a\.system_generated\logs\transcript.jsonl"
edits = []

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        if data.get('type') == 'PLANNER_RESPONSE' and data.get('tool_calls'):
            for call in data['tool_calls']:
                name = call.get('name')
                args = call.get('args', {})
                if name in ['replace_file_content', 'multi_replace_file_content']:
                    target = args.get('TargetFile', '')
                    if 'ogc2026/baseline/alns_optimizer.py' in target or 'ogc2026/baseline/geometry_oracle.py' in target:
                        edits.append({
                            'timestamp': data.get('created_at'),
                            'file': target.strip('"'),
                            'target': args.get('TargetContent', '').strip('"'),
                            'replacement': args.get('ReplacementContent', '').strip('"'),
                            'name': name,
                            'chunks': args.get('ReplacementChunks', [])
                        })

# Only after 2026-07-21T18:00:58Z
recent_edits = [e for e in edits if e['timestamp'] > '2026-07-21T18:00:58Z']

# Apply backwards
recent_edits.reverse()

for edit in recent_edits:
    filepath = edit['file']
    print(f"Reverting {edit['timestamp']} on {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    # Standardize newlines in edit contents to match file's if needed, though they usually match literal \n
    # The JSON parser already handles \n. But let's be careful about Windows \r\n.
    # Python reads \r\n as \n in text mode.
    
    if edit['name'] == 'replace_file_content':
        repl = edit['replacement'].replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"')
        targ = edit['target'].replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"')
        
        # We need to replace `repl` with `targ`
        if repl in content:
            content = content.replace(repl, targ, 1)
        else:
            print(f"WARNING: Could not find replacement string to revert!")
            # Fallback: maybe newlines are different
            if repl.replace('\n', '\r\n') in content:
                content = content.replace(repl.replace('\n', '\r\n'), targ.replace('\n', '\r\n'), 1)
            else:
                print("STILL FAILED")
                print("REPL WAS:", repr(repl))
    elif edit['name'] == 'multi_replace_file_content':
        for chunk in edit['chunks']:
            repl = chunk['ReplacementContent'].replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"')
            targ = chunk['TargetContent'].replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"')
            if repl in content:
                content = content.replace(repl, targ, 1)
            else:
                print(f"WARNING: Could not find chunk replacement string to revert!")
                
    with open(filepath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content)
        
print("Revert complete.")
