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
        L = 80.0   # length (X)
        W = 20.0   # width (Y)
        H = 20.0   # height (Z)
    
        cut_L = L / 4       # 20.0  (1/4 length)
        cut_W = W           # 20.0  (same width)
        cut_H = H * 3 / 4  # 15.0  (3/4 height)
    
        # --- Step 1: Create the base long rectangular prism ---
        base = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = L * W * H
        print(f"[Step 1 - Base box] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base box] Expected:    x={L:.2f}, y={W:.2f}, z={H:.2f}")
        print(f"[Step 1 - Base box] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Base box] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb1.xlen - L) < 0.01 and abs(bb1.ylen - W) < 0.01 and abs(bb1.zlen - H) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Define the cutout box ---
        # The cutout is on the RIGHT side (max X), same width (Y), 3/4 height.
        # We cut from the TOP so the notch is visible from above.
        # Base box spans: X: -40..+40, Y: -10..+10, Z: -10..+10
        # Cutout spans:   X: +20..+40 (right 1/4), Y: -10..+10 (full width), Z: -5..+10 (top 3/4)
        # Cutout center:  X = 30, Y = 0, Z = 2.5
    
        cut_cx = (L / 2) - (cut_L / 2)   # 40 - 10 = 30
        cut_cy = 0.0
        cut_cz = (H / 2) - (cut_H / 2)   # 10 - 7.5 = 2.5
    
        cutout = cq.Workplane("XY").box(cut_L, cut_W, cut_H).translate((cut_cx, cut_cy, cut_cz))
    
        # --- Debug: Step 2 ---
        bb2 = cutout.val().BoundingBox()
        vol2 = cutout.val().Volume()
        expected_vol2 = cut_L * cut_W * cut_H
        print(f"\n[Step 2 - Cutout box] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cutout box] Expected:    x={cut_L:.2f}, y={cut_W:.2f}, z={cut_H:.2f}")
        print(f"[Step 2 - Cutout box] Center: ({(bb2.xmin+bb2.xmax)/2:.2f}, {(bb2.ymin+bb2.ymax)/2:.2f}, {(bb2.zmin+bb2.zmax)/2:.2f})")
        print(f"[Step 2 - Cutout box] Expected center: ({cut_cx:.2f}, {cut_cy:.2f}, {cut_cz:.2f})")
        print(f"[Step 2 - Cutout box] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Cutout box] X range: {bb2.xmin:.2f} to {bb2.xmax:.2f} (expected: 20.00 to 40.00)")
        print(f"[Step 2 - Cutout box] Z range: {bb2.zmin:.2f} to {bb2.zmax:.2f} (expected: -5.00 to 10.00)")
        dim_ok = (abs(bb2.xlen - cut_L) < 0.01 and abs(bb2.ylen - cut_W) < 0.01 and abs(bb2.zlen - cut_H) < 0.01)
        pos_ok = (abs(bb2.xmin - 20.0) < 0.01 and abs(bb2.xmax - 40.0) < 0.01)
        print(f"[Step 2 - Cutout box] {'PASS' if dim_ok and pos_ok else 'MISMATCH: cutout dimensions or position wrong'}")
    
        # --- Step 3: Subtract the cutout from the base ---
        result = base.cut(cutout)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 - expected_vol2
        face_count = result.faces().size()
        # Face count reasoning:
        # Original 6 faces: left(-X), right(+X), front(+Y), back(-Y), top(+Z), bottom(-Z)
        # Cutout touches right face fully (removed) and top face partially (trimmed to left 3/4)
        # New faces added: step at X=+20 (vertical inner wall), notch floor at Z=-5 (horizontal inner floor)
        # Front/back faces become L-shaped but remain single planar faces each
        # Result: left(1) + front(1) + back(1) + bottom(1) + top-remaining(1) + step-vertical(1) + notch-floor(1) + right-lower(1) = 8
        print(f"\n[Step 3 - After cut] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - After cut] Expected overall bbox: x={L:.2f}, y={W:.2f}, z={H:.2f}")
        print(f"[Step 3 - After cut] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - After cut] Face count: {face_count} (expected: 8)")
        vol_ok = abs(vol3 - expected_vol3) < 0.1
        bbox_ok = (abs(bb3.xlen - L) < 0.01 and abs(bb3.ylen - W) < 0.01 and abs(bb3.zlen - H) < 0.01)
        print(f"[Step 3 - After cut] Volume {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 3 - After cut] BBox {'PASS' if bbox_ok else 'MISMATCH'}")
        print(f"[Step 3 - After cut] Face count {'PASS' if face_count == 8 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        VOL_TOL_REL = 0.001  # 0.1% relative tolerance
    
        # Overall bounding box should still be the original dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Volume: base minus cutout
        expected_vol = L * W * H - cut_L * cut_W * cut_H
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < VOL_TOL_REL, \
            f"Volume: expected {expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 8 faces after the notch cut from the top-right
        assert result.faces().size() == 8, \
            f"Face count: expected 8 (notch cut), got {result.faces().size()}"
    
        # Verify the cutout region: a point inside the cutout volume should NOT be inside the result
        # Cutout region center: X=30, Y=0, Z=2.5
        inside_cutout = result.val().isInside((30.0, 0.0, 2.5))
        assert not inside_cutout, \
            f"Point (30, 0, 2.5) should be OUTSIDE (in cutout region) but isInside returned True"
    
        # Verify a point in the remaining solid (left side) IS inside
        inside_left = result.val().isInside((-30.0, 0.0, 0.0))
        assert inside_left, \
            f"Point (-30, 0, 0) should be INSIDE the solid but isInside returned False"
    
        # Verify a point in the bottom-right (below cutout) IS inside
        inside_bottom_right = result.val().isInside((30.0, 0.0, -7.5))
        assert inside_bottom_right, \
            f"Point (30, 0, -7.5) should be INSIDE the solid (below cutout) but isInside returned False"
    
        # Bounding box extents: right side still reaches X=40, left side reaches X=-40
        assert abs(bb.xmax - L/2) < TOL, f"Max X: expected {L/2}, got {bb.xmax}"
        assert abs(bb.xmin - (-L/2)) < TOL, f"Min X: expected {-L/2}, got {bb.xmin}"
        assert abs(bb.zmax - H/2) < TOL, f"Max Z: expected {H/2}, got {bb.zmax}"
        assert abs(bb.zmin - (-H/2)) < TOL, f"Min Z: expected {-H/2}, got {bb.zmin}"
    
        # Cutout dimensions verification via bounding box checks:
        # The step face should exist at X = L/2 - cut_L = 20
        # Check that a point just left of the step (X=19.9) at top height is inside
        inside_step_left = result.val().isInside((19.9, 0.0, 5.0))
        assert inside_step_left, \
            f"Point (19.9, 0, 5) should be INSIDE (just left of step) but isInside returned False"
    
        # Check that a point just right of the step (X=20.1) at top height is outside (in cutout)
        inside_step_right = result.val().isInside((20.1, 0.0, 5.0))
        assert not inside_step_right, \
            f"Point (20.1, 0, 5) should be OUTSIDE (in cutout region) but isInside returned True"
    
        # The notch floor should be at Z = H/2 - cut_H = 10 - 15 = -5
        # Point just above floor (Z=-4.9) in the right section should be outside (in cutout)
        inside_above_floor = result.val().isInside((30.0, 0.0, -4.9))
        assert not inside_above_floor, \
            f"Point (30, 0, -4.9) should be OUTSIDE (in cutout region) but isInside returned True"
    
        # Point just below floor (Z=-5.1) in the right section should be inside
        inside_below_floor = result.val().isInside((30.0, 0.0, -5.1))
        assert inside_below_floor, \
            f"Point (30, 0, -5.1) should be INSIDE (below notch floor) but isInside returned False"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00031637/gpt_generated.stl')
