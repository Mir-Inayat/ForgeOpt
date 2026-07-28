import json

for i, f in [(1, 'prob_1.json'), (2, 'prob_2.json'), (3, 'prob_3.json'), (4, 'prob_13.json'), (5, 'prob_14.json'), (6, 'prob_18.json')]:
    try:
        with open(f'../../train/{f}', 'r') as fp:
            d = json.load(fp)
            print(f'P{i}: {len(d["blocks"])}')
    except Exception as e:
        print(f'P{i}: Error - {e}')
