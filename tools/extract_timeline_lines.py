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
                    if 'ogc2026/baseline/' in target:
                        filename = target.split('ogc2026/baseline/')[-1].strip('"')
                        sl = args.get('StartLine', '?')
                        el = args.get('EndLine', '?')
                        lines = f"{sl}-{el}"
                        edits.append({
                            'timestamp': data.get('created_at'),
                            'file': filename,
                            'lines': lines,
                            'summary': args.get('toolSummary', '').strip('"'),
                            'description': args.get('Description', '').strip('"')
                        })
                elif name == 'write_to_file':
                    target = args.get('TargetFile', '')
                    if 'ogc2026/baseline/' in target:
                        filename = target.split('ogc2026/baseline/')[-1].strip('"')
                        edits.append({
                            'timestamp': data.get('created_at'),
                            'file': filename,
                            'lines': "ALL",
                            'summary': args.get('toolSummary', '').strip('"'),
                            'description': args.get('Description', '').strip('"')
                        })

# Only after 2026-07-21T18:00:58Z (Z1.14 end)
recent = [e for e in edits if e['timestamp'] > '2026-07-21T18:00:58Z']

print(f"{'Timestamp':<22} | {'File':<20} | {'Lines':<8} | {'Description'}")
print("-" * 120)
for e in recent:
    print(f"{e['timestamp']:<22} | {e['file']:<20} | {e['lines']:<8} | {e['description']}")
