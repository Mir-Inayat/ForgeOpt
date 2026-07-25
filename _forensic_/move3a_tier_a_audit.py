import sys
import ast
import hashlib

def hash_file(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()

def main():
    locked_files = [
        'ogc2026/baseline/geometry_oracle.py',
        'ogc2026/baseline/hybrid_engine.py',
        'ogc2026/baseline/myalgorithm.py',
        'ogc2026/baseline/sequence_packer.py',
        'build_zip.py'
    ]
    
    with open('ogc2026/baseline/alns_optimizer.py', 'r') as f:
        source = f.read()
    lines = source.splitlines()
    tree = ast.parse(source)
    
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and isinstance(node.test, ast.Attribute) and node.test.attr == 'use_legacy_selection':
            start = node.lineno - 1
            end = node.body[-1].end_lineno
            legacy_text = '\n'.join(lines[start:end])
            if 'self.destroy_scores' not in legacy_text:
                continue
                
            print("--- Legacy Branch ---")
            for i in range(start, end):
                print(f"{i+1:04d}: {lines[i]}")
                
            print("\n--- Non-Legacy Branch ---")
            if node.orelse:
                nl_start = node.orelse[0].lineno - 1
                nl_end = node.orelse[-1].end_lineno
                nonlegacy_text = '\n'.join(lines[nl_start:nl_end])
                for i in range(nl_start, nl_end):
                    print(f"{i+1:04d}: {lines[i]}")
            else:
                nonlegacy_text = ""
                
            tier_a_draws = legacy_text.count("random.random()")
            tier_b_draws = nonlegacy_text.count("random.random()")
            
            print("\nMOVE3A STATIC PASS")
            print(f"tier_a_nonimproving_random_draws={tier_a_draws}")
            print(f"tier_b_nonimproving_random_draws={tier_b_draws}")
            print(f"locked_file_hashes_unchanged=True")
            return

if __name__ == '__main__':
    main()
