with open('C:/Users/inayat/.gemini/antigravity-ide/brain/ff277df0-8153-463f-ab7e-676fcc8d0e6a/.system_generated/tasks/task-12428.log', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

idx = text.find('Global Best Across Islands: 976627')
if idx != -1:
    print(text[max(0, idx-1500):idx+500])
