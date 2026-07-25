import dis, marshal

def get_names(code):
    names = []
    if hasattr(code, 'co_name'):
        names.append(code.co_name)
    for c in getattr(code, 'co_consts', []):
        if hasattr(c, 'co_code'):
            names.extend(get_names(c))
    return names

f = open('C:/Users/inayat/Desktop/HardestChallenge/ogc2026/baseline/__pycache__/alns_optimizer.cpython-312.pyc', 'rb')
f.read(16)
code = marshal.load(f)
print(get_names(code))
