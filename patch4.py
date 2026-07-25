import os, sys

with open('ogc2026/baseline/myalgorithm.py', 'r') as f:
    content = f.read()

content = content.replace(
    '            # Run ALNS on Macro instance\n            remaining = timelimit - (time.time() - t_start)\n            macro_sol = _run_algorithm_core(macro_prob, remaining, is_behemoth_origin=True, original_n_blocks=n_blocks)',
    '''            # Run ALNS on Macro instance
            remaining = timelimit - (time.time() - t_start)
            
            from alns_optimizer import ALNSOptimizer
            optimizer = ALNSOptimizer(macro_prob)
            best_score, best_assigns = optimizer.optimize(time_limit=remaining)
            
            macro_sol = None
            if best_assigns is not None:
                macro_sol = {"operations": _build_operations(best_assigns)}'''
)

with open('ogc2026/baseline/myalgorithm.py', 'w') as f:
    f.write(content)
print('Patched successfully')
