with open('C:/Users/inayat/.gemini/antigravity-ide/brain/ff277df0-8153-463f-ab7e-676fcc8d0e6a/.system_generated/tasks/task-12428.log', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'prob_3', text)]
for idx in matches:
    print("="*40)
    print(text[max(0, idx-200):min(len(text), idx+600)])
