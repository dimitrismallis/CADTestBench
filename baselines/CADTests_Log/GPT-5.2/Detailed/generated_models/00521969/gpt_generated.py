import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        L = 0.74999   # length in X
        W = 0.73843   # width in Y
        H = 0.11078   # height in Z
        R = 0.038     # fillet radius on edges
    
        TOL_BB = 1e-3
    
        # --- Step 1: Create base rectangular prism ---
        # Centered on origin by default
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base box] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Base box] Expected: x={L:.5f}, y={W:.5f}, z={H:.5f}")
        print(f"[Step 1 - Base box] Volume: {vol1:.8f} (expected {expected_vol1:.8f})")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected: 6)")
        pass_step1 = (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - H) < 1e-6)
        print(f"[Step 1 - Base box] {'PASS' if pass_step1 else 'MISMATCH: base dimensions incorrect'}")
    
        # --- Step 2: Fillet edges with radius R ---
        # Apply fillet to all edges (includes vertical + top/bottom perimeter edges).
        # This produces a rounded-rectangle prism.
        result = result.edges().fillet(R)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_faces2 = result.faces("%Cylinder").size()
        print(f"[Step 2 - Fillet] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f} (should remain ~same)")
        print(f"[Step 2 - Fillet] Volume: {vol2:.8f} (should be < {expected_vol1:.8f})")
        print(f"[Step 2 - Fillet] Faces: {result.faces().size()} (expected: > 6)")
        print(f"[Step 2 - Fillet] Cylindrical faces: {cyl_faces2} (expected: > 0)")
        pass_step2 = (
            abs(bb2.xlen - L) < TOL_BB and
            abs(bb2.ylen - W) < TOL_BB and
            abs(bb2.zlen - H) < TOL_BB and
            cyl_faces2 > 0 and
            vol2 < expected_vol1
        )
        print(f"[Step 2 - Fillet] {'PASS' if pass_step2 else 'MISMATCH: fillet may not have applied or extents/volume unexpected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol_final = solid.Volume()
    
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        assert abs(bb.xlen - L) < TOL_BB, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL_BB, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL_BB, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final > 0, f"Expected cylindrical faces from fillets, got {cyl_faces_final}"
    
        sharp_vol = expected_vol1
        assert vol_final > 0, f"Volume must be positive, got {vol_final}"
        assert vol_final < sharp_vol, f"Expected volume < sharp box volume {sharp_vol}, got {vol_final}"
    
        # Loose lower bound: filleting all 12 edges removes material but should not remove the majority.
        assert vol_final > 0.7 * sharp_vol, f"Volume too small: expected > {0.7*sharp_vol}, got {vol_final}"
    
        # Centering check
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Expected centered at origin, got Center=({c.x},{c.y},{c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00521969/gpt_generated.stl')
