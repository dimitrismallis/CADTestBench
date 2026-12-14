import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 1.05964       # original length (X)
        W = 0.56859       # original width (Y)
        H = 0.26362       # original height (Z)
    
        cut_L = 0.206758  # cutout length (X) — stated ~1/4 of L
        cut_W = W         # cutout width same as original
        cut_H = 0.186082  # cutout height (Z) — stated ~3/4 of H
    
        print(f"[Params] Base: L={L}, W={W}, H={H}")
        print(f"[Params] Cutout: cut_L={cut_L}, cut_W={cut_W}, cut_H={cut_H}")
        print(f"[Params] cut_L / L = {cut_L/L:.4f} (expected ~0.25)")
        print(f"[Params] cut_H / H = {cut_H/H:.4f} (expected ~0.75)")
    
        # --- Step 1: Base rectangular prism centered at origin ---
        base = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = L * W * H
        print(f"\n[Step 1 - Base Box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base Box] Expected:    x={L:.5f}, y={W:.5f}, z={H:.5f}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Box] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base Box] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Cut out smaller rectangular prism from the right side ---
        # Base box spans X: [-L/2, +L/2], Y: [-W/2, +W/2], Z: [-H/2, +H/2]
        # Cutout is on the right side (max X), full width (Y), top portion (max Z)
        # Cutout spans:
        #   X: [L/2 - cut_L, L/2]
        #   Y: [-W/2, W/2]  (full width)
        #   Z: [H/2 - cut_H, H/2]  (from top down by cut_H)
        #
        # Center of cutout box:
        #   cx = L/2 - cut_L/2
        #   cy = 0
        #   cz = H/2 - cut_H/2
    
        cx = L/2 - cut_L/2
        cy = 0.0
        cz = H/2 - cut_H/2
    
        print(f"\n[Step 2 - Cutout] Cutout center: cx={cx:.5f}, cy={cy:.5f}, cz={cz:.5f}")
        print(f"[Step 2 - Cutout] Cutout spans X: [{L/2 - cut_L:.5f}, {L/2:.5f}]")
        print(f"[Step 2 - Cutout] Cutout spans Z: [{H/2 - cut_H:.5f}, {H/2:.5f}]")
    
        # Create the cutout box and subtract it
        cutout = cq.Workplane("XY").box(cut_L, cut_W, cut_H).translate((cx, cy, cz))
    
        result = base.cut(cutout)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_vol - (cut_L * cut_W * cut_H)
        face_count = result.faces().size()
        print(f"\n[Step 2 - After Cut] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - After Cut] Expected BB: x={L:.5f}, y={W:.5f}, z={H:.5f}")
        print(f"[Step 2 - After Cut] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - After Cut] Volume diff: {abs(vol2 - expected_vol2):.8f}")
        print(f"[Step 2 - After Cut] Faces: {face_count} (expected: ~8 for L-shaped step)")
        print(f"[Step 2 - After Cut] BB x {'PASS' if abs(bb2.xlen - L) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - After Cut] BB y {'PASS' if abs(bb2.ylen - W) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - After Cut] BB z {'PASS' if abs(bb2.zlen - H) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - After Cut] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # Check that the cutout region is actually empty (point inside cutout should be outside solid)
        # Test point inside the cutout region (slightly inside from the boundary)
        test_x = L/2 - cut_L/2  # middle of cutout in X
        test_y = 0.0
        test_z = H/2 - cut_H/4  # upper portion of cutout in Z
        test_point = (test_x, test_y, test_z)
        is_inside = result.val().isInside(test_point)
        print(f"[Step 2 - After Cut] Test point {test_point} inside solid: {is_inside} (expected: False — should be in cutout)")
    
        # Test point that should still be solid (left side, full height)
        test_solid_x = -L/4  # left portion
        test_solid_z = H/4   # middle height
        test_solid_point = (test_solid_x, 0.0, test_solid_z)
        is_solid = result.val().isInside(test_solid_point)
        print(f"[Step 2 - After Cut] Test solid point {test_solid_point} inside solid: {is_solid} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
    
        # Bounding box should match original dimensions (cut doesn't change overall BB)
        assert abs(bb_final.xlen - L) < TOL, f"Final X: expected {L}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - W) < TOL, f"Final Y: expected {W}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - H) < TOL, f"Final Z: expected {H}, got {bb_final.zlen}"
    
        # Volume: base minus cutout
        final_vol = result.val().Volume()
        expected_final_vol = L * W * H - cut_L * cut_W * cut_H
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {final_vol:.6f}"
    
        # Face count: L-shaped step cut creates 8 faces
        # Original box has 6 faces; cutting a corner step adds 2 new faces (step face + inner face)
        # but removes 2 partial faces → net result is 8 faces
        assert result.faces().size() == 8, \
            f"Face count: expected 8, got {result.faces().size()}"
    
        # The cutout region should be empty (outside the solid)
        assert not result.val().isInside((test_x, test_y, test_z)), \
            f"Cutout region should be empty but point {test_point} is inside solid"
    
        # The non-cut region should be solid
        assert result.val().isInside(test_solid_point), \
            f"Solid region should be filled but point {test_solid_point} is outside solid"
    
        # Bounding box extents: right side at +L/2, left at -L/2
        assert abs(bb_final.xmax - L/2) < TOL, f"xmax: expected {L/2}, got {bb_final.xmax}"
        assert abs(bb_final.xmin + L/2) < TOL, f"xmin: expected {-L/2}, got {bb_final.xmin}"
        assert abs(bb_final.zmax - H/2) < TOL, f"zmax: expected {H/2}, got {bb_final.zmax}"
        assert abs(bb_final.zmin + H/2) < TOL, f"zmin: expected {-H/2}, got {bb_final.zmin}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Shape: L={bb_final.xlen:.5f}, W={bb_final.ylen:.5f}, H={bb_final.zlen:.5f}")
        print(f"[Final Verification] Volume: {final_vol:.6f} (expected: {expected_final_vol:.6f})")
        print(f"[Final Verification] Faces: {result.faces().size()}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00031637/gpt_generated.stl')
