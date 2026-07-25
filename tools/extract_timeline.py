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
                if name in ['replace_file_content', 'multi_replace_file_content', 'write_to_file']:
                    target = args.get('TargetFile', '')
                    if 'ogc2026/baseline/' in target:
                        filename = target.split('ogc2026/baseline/')[-1].strip('"')
                        edits.append({
                            'timestamp': data.get('created_at'),
                            'file': filename,
                            'action': name,
                            'summary': args.get('toolSummary', '').strip('"'),
                            'description': args.get('Description', '').strip('"'),
                            'instruction': args.get('Instruction', '').strip('"')
                        })

print(f"{'Timestamp':<25} | {'File':<25} | {'Summary':<30} | {'Instruction'}")
print("-" * 120)
for e in edits:
    print(f"{e['timestamp']:<25} | {e['file']:<25} | {e['summary']:<30} | {e['instruction']}")
