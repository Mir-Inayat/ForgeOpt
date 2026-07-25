import os, sys

with open('ogc2026/baseline/myalgorithm.py', 'r') as f:
    content = f.read()

shadow_code = """
def shadow_evaluate_macro(macro_prob, macro_sol):
    import utils
    feas_macro = utils.check_feasibility(macro_prob, macro_sol)
    if not feas_macro.get('feasible'):
        return feas_macro

    w1 = macro_prob.get('weights', {}).get('w1', 1.0)
    w2 = macro_prob.get('weights', {}).get('w2', 1.0)
    w3 = macro_prob.get('weights', {}).get('w3', 1.0)

    obj1_shadow = 0.0
    for exit_t_str, ops in macro_sol.get('operations', {}).items():
        exit_time = int(exit_t_str)
        for op in ops:
            if op['type'] == 'EXIT':
                b_id = op['block_id']
                block_data = macro_prob['blocks'][str(b_id)]
                if 'sub_block_due_dates' in block_data:
                    for d_i in block_data['sub_block_due_dates']:
                        if exit_time > d_i:
                            obj1_shadow += exit_time - d_i
                else:
                    dd = float(block_data['due_date'])
                    if exit_time > dd:
                        obj1_shadow += exit_time - dd

    feas_macro['obj1'] = obj1_shadow
    feas_macro['objective'] = w1 * obj1_shadow + w2 * feas_macro['obj2'] + w3 * feas_macro['obj3']
    return feas_macro

"""

if 'def shadow_evaluate_macro' not in content:
    content = shadow_code + content

content = content.replace(
    'feas_macro = utils.check_feasibility(macro_prob, macro_sol)',
    'feas_macro = shadow_evaluate_macro(macro_prob, macro_sol)'
)

asserts_code = """
                # CHECKPOINT B: Evaluate directly on prob_info without repairs
                feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)
                print(f"[CHECKPOINT B] Unpacked Score: {feas_unpacked.get('objective')} (Z1={feas_unpacked.get('obj1')}, Z2={feas_unpacked.get('obj2')}, Z3={feas_unpacked.get('obj3')})", flush=True)

                assert feas_macro.get("obj3") == feas_unpacked.get("obj3"), f"Z3 PARITY FAILURE: Z3_A={feas_macro.get('obj3')}, Z3_B={feas_unpacked.get('obj3')}"
                assert feas_macro.get("obj1") == feas_unpacked.get("obj1"), f"Z1 PARITY FAILURE: Z1_A={feas_macro.get('obj1')}, Z1_B={feas_unpacked.get('obj1')}"
                print("ASSERT PASSED: Z3_A == Z3_B AND Z1_A == Z1_B", flush=True)
"""
content = content.replace(
    '                feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)\n                print(f"[CHECKPOINT B] Unpacked Score: {feas_unpacked.get(\'objective\')} (Z1={feas_unpacked.get(\'obj1\')}, Z2={feas_unpacked.get(\'obj2\')}, Z3={feas_unpacked.get(\'obj3\')})", flush=True)',
    asserts_code.strip('\n')
)

with open('ogc2026/baseline/myalgorithm.py', 'w') as f:
    f.write(content)
