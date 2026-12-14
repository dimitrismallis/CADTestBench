import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Base rectangular block 0.75 (X) x 0.5 (Y) x 0.75 (Z) ---
        result = cq.Workplane("XY").box(0.75, 0.5, 0.75)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.75 * 0.5 * 0.75
        face_count = result.faces().size()
        print(f"[Step 1 - Base block] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base block] Expected: 0.75 x 0.5 x 0.75")
        print(f"[Step 1 - Base block] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base block] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen - 0.75) < 0.001 and abs(bb.ylen - 0.5) < 0.001 and abs(bb.zlen - 0.75) < 0.001 else 'MISMATCH: dimensions wrong'}")
        print(f"[Step 1 - Base block] Volume check: {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
    
        # --- Step 2: Cut the U-slot from the top using a cutter box ---
        # The cutout is 0.25 (X) x 0.5 (Y) x 0.25 (Z deep), centered in X, full Y, from top.
        # Block is centered at origin: X from -0.375 to +0.375, Y from -0.25 to +0.25, Z from -0.375 to +0.375
        # Cutout: X centered at 0 (width 0.25), Y full span (0.5), Z from top (0.375) down 0.25 to (0.125)
        # Cutter box center: x=0, y=0, z = 0.375 - 0.125 = 0.25
        # We use a slightly oversized Y (0.6 > 0.5) to avoid boundary coincidence issues
        cutter = cq.Workplane("XY").box(0.25, 0.6, 0.25, centered=True).translate((0, 0, 0.25))
    
        # --- Debug: Step 2a - Cutter box ---
        bb_c = cutter.val().BoundingBox()
        print(f"\n[Step 2a - Cutter] BoundingBox: x={bb_c.xlen:.4f}, y={bb_c.ylen:.4f}, z={bb_c.zlen:.4f}")
        print(f"[Step 2a - Cutter] Z range: {bb_c.zmin:.4f} to {bb_c.zmax:.4f}")
        print(f"[Step 2a - Cutter] Expected: 0.25 x 0.6 x 0.25, Z from 0.125 to 0.375")
        print(f"[Step 2a - Cutter] {'PASS' if abs(bb_c.xlen - 0.25) < 0.001 and abs(bb_c.zmin - 0.125) < 0.001 and abs(bb_c.zmax - 0.375) < 0.001 else 'MISMATCH'}")
    
        # Perform the cut
        result = result.cut(cutter)
    
        # --- Debug: Step 2b - After cut ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cutout_vol = 0.25 * 0.5 * 0.25  # actual material removed (clamped to block Y)
        expected_vol2 = expected_vol - cutout_vol
        face_count2 = result.faces().size()
        print(f"\n[Step 2b - U cutout] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2b - U cutout] Expected BBox: 0.75 x 0.5 x 0.75 (unchanged outer dims)")
        print(f"[Step 2b - U cutout] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2b - U cutout] Faces: {face_count2}")
        print(f"[Step 2b - U cutout] BBox check: {'PASS' if abs(bb2.xlen - 0.75) < 0.001 and abs(bb2.ylen - 0.5) < 0.001 and abs(bb2.zlen - 0.75) < 0.001 else 'MISMATCH: outer dims changed'}")
        print(f"[Step 2b - U cutout] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 0.0001 else 'MISMATCH'}")
    
        # Check the cutout is present by testing points
        solid = result.val()
        # Point inside the cutout (should be outside solid)
        test_in_cutout = (0.0, 0.0, 0.25)
        # Point in left leg (should be inside solid)
        test_in_left_leg = (-0.3, 0.0, 0.25)
        # Point in right leg (should be inside solid)
        test_in_right_leg = (0.3, 0.0, 0.25)
        # Point in base (should be inside solid)
        test_in_base = (0.0, 0.0, -0.2)
    
        print(f"[Step 2b] Point {test_in_cutout} in solid (expect False): {solid.isInside(test_in_cutout)} {'PASS' if not solid.isInside(test_in_cutout) else 'MISMATCH'}")
        print(f"[Step 2b] Point {test_in_left_leg} in solid (expect True): {solid.isInside(test_in_left_leg)} {'PASS' if solid.isInside(test_in_left_leg) else 'MISMATCH'}")
        print(f"[Step 2b] Point {test_in_right_leg} in solid (expect True): {solid.isInside(test_in_right_leg)} {'PASS' if solid.isInside(test_in_right_leg) else 'MISMATCH'}")
        print(f"[Step 2b] Point {test_in_base} in solid (expect True): {solid.isInside(test_in_base)} {'PASS' if solid.isInside(test_in_base) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box should remain 0.75 x 0.5 x 0.75
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - 0.75) < TOL, f"Final X: expected 0.75, got {bb_f.xlen}"
        assert abs(bb_f.ylen - 0.5) < TOL, f"Final Y: expected 0.5, got {bb_f.ylen}"
        assert abs(bb_f.zlen - 0.75) < TOL, f"Final Z: expected 0.75, got {bb_f.zlen}"
    
        # Volume: base block minus cutout
        base_vol = 0.75 * 0.5 * 0.75
        cut_vol = 0.25 * 0.5 * 0.25
        expected_final_vol = base_vol - cut_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < 0.0001, \
            f"Volume: expected {expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # No cylindrical faces (no holes)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Horizontal faces (|Z): bottom(1) + slot floor(1) + 2 leg tops = 4
        horiz_faces = result.faces("|Z").size()
        assert horiz_faces == 4, f"Horizontal faces: expected 4, got {horiz_faces}"
    
        # Cutout region: point at center of slot should be outside solid
        solid_f = result.val()
        assert not solid_f.isInside((0.0, 0.0, 0.25)), \
            "Point (0,0,0.25) should be in the cutout (outside solid)"
    
        # Leg material: points in legs should be inside solid
        assert solid_f.isInside((-0.3, 0.0, 0.25)), \
            "Point (-0.3, 0, 0.25) should be inside left leg"
        assert solid_f.isInside((0.3, 0.0, 0.25)), \
            "Point (0.3, 0, 0.25) should be inside right leg"
    
        # Base material: point in base should be inside solid
        assert solid_f.isInside((0.0, 0.0, -0.2)), \
            "Point (0, 0, -0.2) should be inside base of U"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00682073/gpt_generated.stl')
