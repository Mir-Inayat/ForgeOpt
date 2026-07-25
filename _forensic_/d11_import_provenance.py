import sys
import os
import json
import hashlib
import inspect
import argparse

def hash_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()
        
def hash_string(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--version', required=True)
    args = parser.parse_args()

    version_abs = os.path.abspath(args.version)
    sys.path.insert(0, version_abs)
    
    first_10_syspath = sys.path[:10]
    
    import myalgorithm
    import alns_optimizer
    import sequence_packer
    import hybrid_engine
    import utils
    
    targets = {
        'myalgorithm': myalgorithm,
        'alns_optimizer': alns_optimizer,
        'sequence_packer': sequence_packer,
        'hybrid_engine': hybrid_engine,
        'utils': utils
    }
    
    imports_provenance = {}
    all_under_intended = True
    for name, mod in targets.items():
        mod_file = getattr(mod, '__file__', None)
        mod_file_abs = os.path.abspath(mod_file) if mod_file else None
        h = hash_file(mod_file_abs) if mod_file_abs and os.path.exists(mod_file_abs) else None
        
        if mod_file_abs:
            under = mod_file_abs.lower().startswith(version_abs.lower())
        else:
            under = False
            
        if not under:
            all_under_intended = False
            
        imports_provenance[name] = {
            "__name__": mod.__name__,
            "__file__": mod_file_abs,
            "sha256": h,
            "under_intended": under
        }
        
    modules_loaded = {}
    for k, v in sys.modules.items():
        if any(x in k for x in ['myalgorithm', 'alns_optimizer', 'sequence_packer', 'hybrid_engine', 'utils', 'baseline', 'ogc2026']):
            vf = getattr(v, '__file__', None)
            modules_loaded[k] = os.path.abspath(vf) if vf else None
            
    source_text = inspect.getsource(alns_optimizer.ALNSOptimizer.optimize)
    source_hash = hash_string(source_text)
    
    lines = source_text.splitlines()
    nonblank = [line for line in lines if line.strip()][:15]
    
    has_current_seq = 'current_seq' in source_text
    has_cacher = 'cacher' in source_text
    has_seq_assign = 'seq =' in source_text
    has_shapecacher = 'ShapeCacher' in source_text
    
    intended_alns_path = os.path.join(version_abs, 'alns_optimizer.py')
    intended_alns_hash = hash_file(intended_alns_path) if os.path.exists(intended_alns_path) else None
    
    alns_file_match = (imports_provenance['alns_optimizer']['sha256'] == intended_alns_hash)
    
    res = {
        "version": args.version,
        "first_10_syspath": first_10_syspath,
        "imports_provenance": imports_provenance,
        "modules_loaded": modules_loaded,
        "optimize_inspect": {
            "source_sha256": source_hash,
            "first_15_nonblank": nonblank,
            "has_current_seq": has_current_seq,
            "has_cacher": has_cacher,
            "has_seq_assign": has_seq_assign,
            "has_shapecacher": has_shapecacher
        },
        "all_under_intended": all_under_intended,
        "alns_file_match": alns_file_match
    }
    
    print(json.dumps(res))
    
if __name__ == '__main__':
    main()
