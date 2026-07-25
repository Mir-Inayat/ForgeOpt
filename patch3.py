import os, sys

with open('ogc2026/baseline/myalgorithm.py', 'r') as f:
    content = f.read()

macro_code = """
    if n_blocks > 250:
        # BEHEMOTH TIER C (Macro Fusion)
        print(f"[MACRO FUSION] Fusing Behemoth instance: {n_blocks} blocks", flush=True)
        t_fusion = time.time()
        import macro_fusion
        try:
            macro_prob, fusion_map = macro_fusion.fuse_blocks(prob_info, target_n=150)
            n_macro = len(macro_prob['blocks'])
            print(f"[MACRO FUSION] Fusion complete: {n_macro} macro-blocks ({time.time()-t_fusion:.1f}s)", flush=True)
            
            # Run ALNS on Macro instance
            remaining = timelimit - (time.time() - t_start)
            macro_sol = _run_algorithm_core(macro_prob, remaining, is_behemoth_origin=True, original_n_blocks=n_blocks)
            
            if macro_sol is not None:
                try:
                    print("[MACRO FUSION] Unpacking Macro Solution...", flush=True)
                    # CHECKPOINT A
                    import utils
                    feas_macro = shadow_evaluate_macro(macro_prob, macro_sol)
                    print(f"[CHECKPOINT A] Macro Score: {feas_macro.get('objective')} (Z1={feas_macro.get('obj1')}, Z2={feas_macro.get('obj2')}, Z3={feas_macro.get('obj3')})", flush=True)

                    unpacked_sol = macro_fusion.unpack_blocks(macro_sol, fusion_map)
                    
                    # CHECKPOINT B: Evaluate directly on prob_info without repairs
                    feas_unpacked = utils.check_feasibility(prob_info, unpacked_sol)
                    print(f"[CHECKPOINT B] Unpacked Score: {feas_unpacked.get('objective')} (Z1={feas_unpacked.get('obj1')}, Z2={feas_unpacked.get('obj2')}, Z3={feas_unpacked.get('obj3')})", flush=True)

                    assert feas_macro.get("obj3") == feas_unpacked.get("obj3"), f"Z3 PARITY FAILURE: Z3_A={feas_macro.get('obj3')}, Z3_B={feas_unpacked.get('obj3')}"
                    assert feas_macro.get("obj1") == feas_unpacked.get("obj1"), f"Z1 PARITY FAILURE: Z1_A={feas_macro.get('obj1')}, Z1_B={feas_unpacked.get('obj1')}"
                    print("ASSERT PASSED: Z3_A == Z3_B AND Z1_A == Z1_B", flush=True)
                    
                    return unpacked_sol
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    print(f"[MACRO FUSION] Validation Error: {e}", flush=True)
                    return macro_sol
            return None
        except Exception as e:
            print(f"[MACRO FUSION] Exception: {e}")
"""

start_idx = content.find('    if n_blocks > 250:\n        # BEHEMOTH TIER C (Macro Fusion)')
if start_idx == -1:
    print('Failed to find start_idx')
    sys.exit(1)
end_idx = content.find('    # Scale Hybrid budget: larger problems need more initial time')
if end_idx == -1:
    print('Failed to find end_idx')
    sys.exit(1)

content = content[:start_idx] + macro_code + '\n' + content[end_idx:]

with open('ogc2026/baseline/myalgorithm.py', 'w') as f:
    f.write(content)
print('Patched correctly this time')
