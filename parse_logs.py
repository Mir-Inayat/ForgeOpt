import os
import json
import glob

log_dir = "c:/Users/inayat/Desktop/HardestChallenge/ServerLogs2"
output_file = "c:/Users/inayat/Desktop/HardestChallenge/discord_parsed.txt"

files = glob.glob(os.path.join(log_dir, "*.json"))

channels_data = []

for file_path in files:
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
        channel_name = data.get('channel', {}).get('name', 'Unknown')
        category = data.get('channel', {}).get('category', '')
        
        # We only consider channels that actually have messages
        messages = data.get('messages', [])
        if not messages:
            continue
            
        # Reverse messages if they are newest-first, Discord exports are usually oldest-first or newest-first?
        # Let's check timestamp.
        # Actually, let's just sort by timestamp.
        messages.sort(key=lambda x: x.get('timestamp', ''))
        
        channels_data.append({
            'name': channel_name,
            'category': category,
            'messages': messages
        })

# Sort channels alphabetically by name to match the previous discord_parsed.txt style
channels_data.sort(key=lambda x: x['name'].lower())

with open(output_file, 'w', encoding='utf-8') as out:
    for i, ch in enumerate(channels_data):
        out.write(f"=== Channel: {ch['name']} ===\n")
        
        for msg in ch['messages']:
            author_name = msg.get('author', {}).get('name', 'Unknown')
            # If author has nickname, maybe use it? The previous one used the username.
            # E.g., 'chungmok.' and '.renelle'
            # Let's just use the 'name' field.
            content = msg.get('content', '')
            if content:
                out.write(f"{author_name}: {content}\n")
            
            # handle attachments if needed?
            attachments = msg.get('attachments', [])
            for att in attachments:
                out.write(f"{author_name}: [Attachment: {att.get('fileName', '')}]\n")
                
        out.write("\n========================================\n")
        if i < len(channels_data) - 1:
            out.write("\n")

print("Parsed and updated discord_parsed.txt")
