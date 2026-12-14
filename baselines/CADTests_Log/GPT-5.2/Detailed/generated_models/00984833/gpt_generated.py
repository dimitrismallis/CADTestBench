import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units are mm by default in CadQuery; using given "units" numerically)
        L = 0.475652
        W_bottom = 0.049547
        W_top = 0.198188  # per prompt (note: numerically larger than W_bottom)
        H = 0.317101
        TOL = 1e-6
    
        # --- Step 1: Bottom rectangle prism (L x W_bottom x H) ---
        result = cq.Workplane("XY").rect(L, W_bottom).extrude(H)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        vol1 = s1.Volume()
        exp_vol1 = L * W_bottom * H
        print(f"[Step 1 - Bottom prism] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Bottom prism] Expected BB: x={L:.6f}, y={W_bottom:.6f}, z={H:.6f}")
        print(f"[Step 1 - Bottom prism] Volume: {vol1:.9f}, expected: {exp_vol1:.9f}")
        print(f"[Step 1 - Bottom prism] Faces: {result.faces().size()} (expected: 6)")
        ok1 = (abs(bb1.xlen - L) < 1e-5 and abs(bb1.ylen - W_bottom) < 1e-5 and abs(bb1.zlen - H) < 1e-5)
        print(f"[Step 1 - Bottom prism] {'PASS' if ok1 else 'MISMATCH: dimensions not as expected'}")
    
        # --- Step 2: Top rectangle prism on top face (L x W_top x H), centered, unioned ---
        # Create it by sketching on the top face workplane and extruding upward.
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").rect(L, W_top).extrude(H)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        exp_vol2 = exp_vol1 + (L * W_top * H)  # union; no overlap volume (stacked)
        print(f"[Step 2 - Add top tier] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Add top tier] Expected BB: x={L:.6f}, y={max(W_bottom, W_top):.6f}, z={(2*H):.6f}")
        print(f"[Step 2 - Add top tier] Volume: {vol2:.9f}, expected: {exp_vol2:.9f}")
        print(f"[Step 2 - Add top tier] Faces: {result.faces().size()} (expected: >= 10 due to tier interface)")
        ok2_dims = (abs(bb2.xlen - L) < 1e-5 and abs(bb2.ylen - max(W_bottom, W_top)) < 1e-5 and abs(bb2.zlen - 2*H) < 1e-5)
        ok2_vol = (abs(vol2 - exp_vol2) / exp_vol2) < 1e-4
        print(f"[Step 2 - Add top tier] {'PASS' if (ok2_dims and ok2_vol) else 'MISMATCH: bounding box or volume unexpected'}")
        print(f"[Step 2 - Add top tier] Planar faces: {result.faces('%Plane').size()} (info)")
        print(f"[Step 2 - Add top tier] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 0)")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
    
        expected_x = L
        expected_y = max(W_bottom, W_top)
        expected_z = 2 * H
        expected_vol = exp_vol2
    
        # Overall bounding box checks
        assert abs(bb.xlen - expected_x) < 1e-5, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 1e-5, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < 1e-5, f"Overall Z height: expected {expected_z}, got {bb.zlen}"
    
        # Volume check (should be exact for two stacked prisms; keep small tolerance)
        rel_err = abs(vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {vol} (rel err {rel_err})"
    
        # Sanity: exactly one solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # No cylindrical faces expected
        assert final.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {final.faces('%Cylinder').size()}"
    
        # Tier interface presence: there should be planar faces at z ~= H (the "step" top of bottom tier not covered)
        # If W_top != W_bottom, some planar area remains at z=H. We can detect faces intersected by a line at z=H.
        # Choose a point on the X axis and at Y where only bottom exists (if W_top > W_bottom then reverse).
        # We'll just assert that there are at least 3 distinct Z-level planar faces: bottom (z=0), interface (z=H), top (z=2H)
        # by checking that faces at >Z and <Z exist, and that there are more than 2 planar faces total.
        planar_count = final.faces("%Plane").size()
        assert planar_count >= 8, f"Expected at least 8 planar faces for a tiered block, got {planar_count}"
    
        # Center of mass should lie at x~0, y~0 by symmetry, z somewhere between (0,2H)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"COM x: expected ~0, got {com.x}"
        assert abs(com.y) < 1e-6, f"COM y: expected ~0, got {com.y}"
        assert 0 < com.z < 2 * H, f"COM z: expected between 0 and {2*H}, got {com.z}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00984833/gpt_generated.stl')
