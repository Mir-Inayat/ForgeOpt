import json
import os

transcript_path = r"C:\Users\inayat\.gemini\antigravity-ide\brain\ff277df0-8153-463f-ab7e-676fcc8d0e6a\.system_generated\logs\transcript_full.jsonl"
edits = []

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        data = json.loads(line)
        if data.get('type') == 'PLANNER_RESPONSE' and data.get('tool_calls'):
            for call in data['tool_calls']:
                name = call.get('name')
                args = call.get('args', {})
                if name in ['replace_file_content', 'multi_replace_file_content', 'write_to_file']:
                    target = args.get('TargetFile', '')
                    if 'ogc2026/baseline/alns_optimizer.py' in target or 'ogc2026/baseline/geometry_oracle.py' in target:
                        edits.append({
                            'timestamp': data.get('created_at'),
                            'file': target.strip('"'),
                            'name': name,
                            'args': args
                        })

# Only up to 2026-07-21T18:00:58Z
valid_edits = [e for e in edits if e['timestamp'] <= '2026-07-21T18:00:58Z']

files = {
    'C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline/alns_optimizer.py': open('C:/Users/inayat/Desktop/HardestChallenge/tools/v26_base/alns_optimizer.py', 'r', encoding='utf-8').read().replace('\r', ''),
    'C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline/geometry_oracle.py': open('C:/Users/inayat/Desktop/HardestChallenge/tools/v26_base/geometry_oracle.py', 'r', encoding='utf-8').read().replace('\r', '')
}

def clean(text):
    return text.replace('\\n', '\n').replace('\\t', '\t').replace('\\"', '"').replace('\r', '')

for edit in valid_edits:
    filepath = edit['file']
    content = files[filepath]
    
    if edit['name'] == 'write_to_file':
        content = clean(edit['args']['CodeContent'])
    elif edit['name'] == 'replace_file_content':
        repl = clean(edit['args']['ReplacementContent'])
        targ = clean(edit['args']['TargetContent'])
        
        if targ in content:
            content = content.replace(targ, repl, 1)
        else:
            print(f"Warning: target not found for {edit['timestamp']} on {filepath}")
            print("TARGET WAS:", repr(targ)[:100])
    elif edit['name'] == 'multi_replace_file_content':
        for chunk in edit['args']['ReplacementChunks']:
            repl = clean(chunk['ReplacementContent'])
            targ = clean(chunk['TargetContent'])
            
            if targ in content:
                content = content.replace(targ, repl, 1)
            else:
                print(f"Warning: target not found for {edit['timestamp']} chunk on {filepath}")
                print("TARGET WAS:", repr(targ)[:100])

    files[filepath] = content

for fp, cont in files.items():
    with open(fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(cont)
        
print("Rebuild complete!")
