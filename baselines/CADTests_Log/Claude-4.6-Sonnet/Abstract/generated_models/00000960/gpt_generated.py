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
        # First rectangle (large base)
        r1_len = 40.0   # X dimension
        r1_dep = 10.0   # Y dimension
        r1_hgt = 30.0   # Z dimension (height)
    
        # Second rectangle (smaller, attaches to right side, starts halfway up)
        r2_len = 20.0   # X dimension
        r2_dep = 10.0   # Y dimension (same depth)
        r2_hgt = 15.0   # Z dimension (height = half of first)
    
        # First box is centered at origin:
        # X: -20 to +20, Y: -5 to +5, Z: -15 to +15
        # Halfway up = Z = 0 (midpoint of first box's Z range)
        # Second box starts at Z=0, goes to Z=15
        # Second box starts at X=20 (right edge), goes to X=40
    
        # --- Step 1: Create the first (large) rectangle box ---
        first_rect = cq.Workplane("XY").box(r1_len, r1_dep, r1_hgt)
    
        # --- Debug: Step 1 ---
        bb1 = first_rect.val().BoundingBox()
        vol1 = first_rect.val().Volume()
        expected_vol1 = r1_len * r1_dep * r1_hgt
        print(f"[Step 1 - First Rectangle] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - First Rectangle] Expected:    x={r1_len:.2f}, y={r1_dep:.2f}, z={r1_hgt:.2f}")
        print(f"[Step 1 - First Rectangle] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - First Rectangle] Faces: {first_rect.faces().size()} (expected: 6)")
        print(f"[Step 1 - First Rectangle] X range: {bb1.xmin:.2f} to {bb1.xmax:.2f}")
        print(f"[Step 1 - First Rectangle] Z range: {bb1.zmin:.2f} to {bb1.zmax:.2f}")
        print(f"[Step 1 - First Rectangle] {'PASS' if abs(bb1.xlen - r1_len) < 0.01 and abs(bb1.zlen - r1_hgt) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the second (smaller) rectangle box ---
        # It starts at the right edge of the first box (X = r1_len/2 = 20)
        # and starts halfway up the first box (Z = 0, which is the midpoint of -15 to +15)
        # Center of second box: X = r1_len/2 + r2_len/2 = 20 + 10 = 30
        #                        Y = 0
        #                        Z = 0 + r2_hgt/2 = 7.5
        r2_cx = r1_len / 2.0 + r2_len / 2.0   # = 30
        r2_cy = 0.0
        r2_cz = 0.0 + r2_hgt / 2.0             # = 7.5
    
        second_rect = (
            cq.Workplane("XY")
            .center(r2_cx, r2_cy)
            .box(r2_len, r2_dep, r2_hgt, centered=(True, True, False))
        )
        # centered=(True, True, False) means: centered in X and Y, but Z starts at workplane (Z=0)
    
        # --- Debug: Step 2 ---
        bb2 = second_rect.val().BoundingBox()
        vol2 = second_rect.val().Volume()
        expected_vol2 = r2_len * r2_dep * r2_hgt
        print(f"\n[Step 2 - Second Rectangle] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Second Rectangle] Expected:    x={r2_len:.2f}, y={r2_dep:.2f}, z={r2_hgt:.2f}")
        print(f"[Step 2 - Second Rectangle] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Second Rectangle] X range: {bb2.xmin:.2f} to {bb2.xmax:.2f} (expected: 20.00 to 40.00)")
        print(f"[Step 2 - Second Rectangle] Z range: {bb2.zmin:.2f} to {bb2.zmax:.2f} (expected: 0.00 to 15.00)")
        x_ok = abs(bb2.xmin - 20.0) < 0.01 and abs(bb2.xmax - 40.0) < 0.01
        z_ok = abs(bb2.zmin - 0.0) < 0.01 and abs(bb2.zmax - 15.0) < 0.01
        print(f"[Step 2 - Second Rectangle] {'PASS' if x_ok and z_ok else 'MISMATCH: position wrong'}")
    
        # --- Step 3: Union the two rectangles ---
        result = first_rect.union(second_rect)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Combined volume = vol1 + vol2 (no overlap since second starts at right edge)
        expected_vol_combined = expected_vol1 + expected_vol2
        print(f"\n[Step 3 - Union] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 3 - Union] Expected X span: {r1_len + r2_len:.2f} (= {r1_len:.0f} + {r2_len:.0f})")
        print(f"[Step 3 - Union] Expected Z span: {r1_hgt:.2f} (first rect is tallest)")
        print(f"[Step 3 - Union] Volume: {vol:.2f} (expected: {expected_vol_combined:.2f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        vol_ok = abs(vol - expected_vol_combined) / expected_vol_combined < 0.01
        x_span_ok = abs(bb.xlen - (r1_len + r2_len)) < 0.01
        z_span_ok = abs(bb.zlen - r1_hgt) < 0.01
        print(f"[Step 3 - Union] Volume {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 3 - Union] X span {'PASS' if x_span_ok else 'MISMATCH'}")
        print(f"[Step 3 - Union] Z span {'PASS' if z_span_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Overall bounding box
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - (r1_len + r2_len)) < TOL, \
            f"Overall X span: expected {r1_len + r2_len}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - r1_dep) < TOL, \
            f"Overall Y span: expected {r1_dep}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - r1_hgt) < TOL, \
            f"Overall Z span: expected {r1_hgt}, got {bb_final.zlen}"
    
        # X range: first rect from -20 to +20, second from +20 to +40 → total -20 to +40
        assert abs(bb_final.xmin - (-r1_len / 2)) < TOL, \
            f"X min: expected {-r1_len/2}, got {bb_final.xmin}"
        assert abs(bb_final.xmax - (r1_len / 2 + r2_len)) < TOL, \
            f"X max: expected {r1_len/2 + r2_len}, got {bb_final.xmax}"
    
        # Z range: first rect from -15 to +15 → total -15 to +15
        assert abs(bb_final.zmin - (-r1_hgt / 2)) < TOL, \
            f"Z min: expected {-r1_hgt/2}, got {bb_final.zmin}"
        assert abs(bb_final.zmax - (r1_hgt / 2)) < TOL, \
            f"Z max: expected {r1_hgt/2}, got {bb_final.zmax}"
    
        # Volume: no overlap between the two boxes
        expected_vol_final = r1_len * r1_dep * r1_hgt + r2_len * r2_dep * r2_hgt
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected {expected_vol_final:.2f}, got {actual_vol:.2f}"
    
        # The second rectangle starts exactly at the midpoint of the first rectangle's height
        # Midpoint of first rect Z: (-15 + 15) / 2 = 0
        # Second rect Z min should be 0
        # Verify by checking that the combined shape has a step at Z=0 on the right side
        # (a face at Z=0 on the right portion)
        # Check that there's a face at Z=0 (bottom of second rect, which is a step face)
        # We can verify via isInside: a point just above Z=0 on the right side should be inside
        shape = result.val()
        # Point inside second rect (right side, above midpoint)
        assert shape.isInside((30.0, 0.0, 7.5)), \
            "Point (30, 0, 7.5) should be inside the second rectangle"
        # Point below midpoint on right side should be OUTSIDE (second rect doesn't extend there)
        assert not shape.isInside((30.0, 0.0, -7.5)), \
            "Point (30, 0, -7.5) should be outside (below second rect's start)"
        # Point inside first rect (left side, below midpoint)
        assert shape.isInside((-10.0, 0.0, -7.5)), \
            "Point (-10, 0, -7.5) should be inside the first rectangle"
    
        # Single solid (union produces one solid)
        assert result.solids().size() == 1, \
            f"Expected 1 solid after union, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00000960/gpt_generated.stl')
