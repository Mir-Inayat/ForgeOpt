import re

with open(r'C:\Users\inayat\Downloads\I need to decide something really good for major p (1).md', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

# Extract sections discussing ShipyardOS / ForgeOpt and cloud native / disruption
keywords = ["ShipyardOS", "ForgeOpt", "Dynamic disruptions", "Cloud And Data Heavy", "Architecture", "System Design", "Roadmap", "Software Engineering"]

for kw in keywords:
    pos = text.find(kw)
    if pos != -1:
        print("="*50)
        print(f"KEYWORD: {kw}")
        print(text[pos:pos+1200])
