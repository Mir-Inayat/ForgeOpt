import json

d = json.load(open('train/prob_1.json'))
b = d['blocks'][0]
print('Block keys:', list(b.keys()))
print('Number of shape entries:', len(b['shape']))
print('First shape entry:', b['shape'][0])
print('---')
if len(b['shape']) > 1:
    print('Second shape entry:', b['shape'][1])
