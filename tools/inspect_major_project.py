import re

with open(r'C:\Users\inayat\Downloads\I need to decide something really good for major p (1).md', 'r', encoding='utf-8', errors='ignore') as f:
    content = f.read()

# Find headers
headers = re.findall(r'^(#{1,3}\s+.*)', content, re.MULTILINE)
print("HEADERS FOUND:")
for h in headers[:40]:
    print(h)
print(f"\nTotal headers: {len(headers)}")
