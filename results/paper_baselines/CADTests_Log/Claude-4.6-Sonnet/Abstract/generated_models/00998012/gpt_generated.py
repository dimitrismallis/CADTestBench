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
        # -----------------------------------------------------------------------
        # Parameters
        # -----------------------------------------------------------------------
        base_l   = 80.0   # base rectangle length (X)
        base_w   = 60.0   # base rectangle width  (Y)
        base_h   = 20.0   # base rectangle height (Z)
    
        l_h      = 30.0   # L-block height (Z)
    
        # L-shape footprint: same as base (80×60), with a notch cut from one corner
        # Notch removes a 40×30 rectangle from the inner corner
        notch_x  = 40.0   # notch size in X
        notch_y  = 30.0   # notch size in Y
    
        # -----------------------------------------------------------------------
        # Step 1: Base rectangular block
        # -----------------------------------------------------------------------
        base = cq.Workplane("XY").box(base_l, base_w, base_h)
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_l * base_w * base_h
        print(f"[Step 1 - Base box] BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base box] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Base box] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb1.xlen - base_l) < 0.01 and abs(bb1.ylen - base_w) < 0.01 and abs(bb1.zlen - base_h) < 0.01 else 'MISMATCH: base box dimensions wrong'}")
    
        # -----------------------------------------------------------------------
        # Step 2: Build L-shaped profile on top of the base
        # -----------------------------------------------------------------------
        # The base box is centered at (0,0,0), so its top face is at z = base_h/2 = 10
        # The base corners in XY are at (±40, ±30).
        # We align the L-shape with the corner at (-40, -30) (min X, min Y corner).
        # The L-shape occupies the full 80×60 footprint MINUS a notch_x × notch_y
        # rectangle cut from the OPPOSITE corner (max X, max Y corner).
        #
        # L-shape vertices (in local workplane coords, origin at center of top face):
        #   Start at (-40, -30)  [min-X, min-Y corner]
        #   Go to   (+40, -30)   [max-X, min-Y corner]
        #   Go to   (+40, +30-notch_y) = (+40, 0)
        #   Go to   (+40-notch_x, 0) = (0, 0)
        #   Go to   (0, +30)         [inner corner of L]
        #   Go to   (-40, +30)       [max-Y, min-X corner]
        #   Close back to (-40, -30)
        #
        # This creates an L that is "missing" the top-right 40×30 block.
    
        half_l = base_l / 2   # 40
        half_w = base_w / 2   # 30
    
        # Vertices of the L-shape (CCW in XY)
        pts = [
            (-half_l,          -half_w),           # A: bottom-left
            ( half_l,          -half_w),           # B: bottom-right
            ( half_l,           half_w - notch_y), # C: right side, up to notch
            ( half_l - notch_x, half_w - notch_y), # D: inner corner of L
            ( half_l - notch_x, half_w),           # E: top of inner leg
            (-half_l,           half_w),           # F: top-left
        ]
    
        # Build the L-shape on the top face of the base
        l_block = (
            base
            .faces(">Z").workplane()
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .lineTo(pts[4][0], pts[4][1])
            .lineTo(pts[5][0], pts[5][1])
            .close()
            .extrude(l_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = l_block.val().BoundingBox()
        vol2 = l_block.val().Volume()
        # Expected volume = base vol + L-shape vol
        l_area = base_l * base_w - notch_x * notch_y   # L footprint area
        expected_vol2 = expected_vol1 + l_area * l_h
        total_h = base_h + l_h
        print(f"\n[Step 2 - L-block] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - L-block] Expected BBox: x={base_l:.2f}, y={base_w:.2f}, z={total_h:.2f}")
        print(f"[Step 2 - L-block] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - L-block] Faces: {l_block.faces().size()}")
        print(f"[Step 2 - L-block] BBox X {'PASS' if abs(bb2.xlen - base_l) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - L-block] BBox Y {'PASS' if abs(bb2.ylen - base_w) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - L-block] BBox Z {'PASS' if abs(bb2.zlen - total_h) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - L-block] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.5 else 'MISMATCH'}")
    
        # -----------------------------------------------------------------------
        # Final object verification
        # -----------------------------------------------------------------------
        TOL = 0.1
    
        # Bounding box
        bb = l_block.val().BoundingBox()
        assert abs(bb.xlen - base_l) < TOL, \
            f"BBox X: expected {base_l}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - base_w) < TOL, \
            f"BBox Y: expected {base_w}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - (base_h + l_h)) < TOL, \
            f"BBox Z: expected {base_h + l_h}, got {bb.zlen:.4f}"
    
        # Z extents: bottom at -base_h/2, top at base_h/2 + l_h
        assert abs(bb.zmin - (-base_h / 2)) < TOL, \
            f"Z min: expected {-base_h/2}, got {bb.zmin:.4f}"
        assert abs(bb.zmax - (base_h / 2 + l_h)) < TOL, \
            f"Z max: expected {base_h/2 + l_h}, got {bb.zmax:.4f}"
    
        # Volume
        expected_total_vol = expected_vol1 + l_area * l_h
        actual_vol = l_block.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected {expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # The L-block should have more than 6 faces (it's not a simple box)
        face_count = l_block.faces().size()
        assert face_count > 6, \
            f"Face count: expected > 6 (L-shape), got {face_count}"
    
        # The notch region at top-right should be OUTSIDE the solid
        # Check that the center of the notch region is NOT inside the solid
        notch_center_x = half_l - notch_x / 2   # = 40 - 20 = 20
        notch_center_y = half_w - notch_y / 2   # = 30 - 15 = 15
        notch_center_z = base_h / 2 + l_h / 2   # midpoint of L-block height
        notch_test_pt  = cq.Vector(notch_center_x, notch_center_y, notch_center_z)
        solid_shape    = l_block.val()
        is_inside      = solid_shape.isInside(notch_test_pt)
        assert not is_inside, \
            f"Notch center {(notch_center_x, notch_center_y, notch_center_z)} should be OUTSIDE solid, but isInside={is_inside}"
    
        # A point in the L-arm (bottom-left region) should be INSIDE the solid
        arm_center_x = -half_l + 10   # well inside left arm
        arm_center_y =  half_w - 10   # well inside top of left arm
        arm_center_z =  base_h / 2 + l_h / 2
        arm_test_pt  = cq.Vector(arm_center_x, arm_center_y, arm_center_z)
        is_arm_inside = solid_shape.isInside(arm_test_pt)
        assert is_arm_inside, \
            f"L-arm center {(arm_center_x, arm_center_y, arm_center_z)} should be INSIDE solid, but isInside={is_arm_inside}"
    
        # A point in the base should be inside
        base_test_pt = cq.Vector(0, 0, 0)
        assert solid_shape.isInside(base_test_pt), \
            "Center of base (0,0,0) should be INSIDE solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return l_block
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998012/gpt_generated.stl')
