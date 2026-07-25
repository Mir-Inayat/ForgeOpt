import json, glob

for path in sorted(glob.glob('train/prob_*.json')):
    d = json.load(open(path))
    bay_w = max(b['width'] for b in d['bays'])
    bay_h = max(b['height'] for b in d['bays'])
    n_blocks = len(d['blocks'])
    sample_bbox = d['blocks'][0]['shape'][0].get('bbox', 'N/A')
    
    # Check layer info
    max_layers = 0
    all_coords = []
    
    for b in d['blocks']:
        for shape in b['shape']:
            layers = shape.get('layers', [])
            max_layers = max(max_layers, len(layers))
            for layer in layers:
                if layer:
                    for point in layer:
                        all_coords.extend(point)
    
    # Print the requested output
    print(f"{path}: n_blocks={n_blocks}, max_bay=({bay_w}, {bay_h}), sample_bbox={sample_bbox}, max_layers={max_layers}")
    
    # Smallest dimension analysis
    # We want to find the precision of the floats
    # Are coordinates bounded? We already have bay_w and bay_h
    # What's the smallest diff? Let's just look at the decimal places
