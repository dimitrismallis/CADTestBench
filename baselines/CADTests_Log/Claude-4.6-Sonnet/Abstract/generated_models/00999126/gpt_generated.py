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
        W = 60.0       # width of rectangle (3x height)
        H = 20.0       # height of rectangle
        depth = 5.0    # extrusion depth
    
        # Cutout heights (centered on left/right edges)
        cut_h = 10.0   # height of both cutouts
    
        # Left cutout length = 3 × right cutout length
        L_right = 5.0
        L_left  = 15.0  # 3 × L_right
    
        # The profile is drawn as a closed polygon in the XY plane.
        # Rectangle corners: bottom-left=(-W/2, -H/2), top-right=(W/2, H/2)
        # Left cutout: notch into the rectangle from the left edge
        #   x from -W/2 to -W/2 + L_left, y from -cut_h/2 to +cut_h/2
        # Right cutout: notch into the rectangle from the right edge
        #   x from W/2 - L_right to W/2, y from -cut_h/2 to +cut_h/2
    
        # We trace the outline counter-clockwise starting from bottom-left corner:
        # 1. (-W/2, -H/2)  bottom-left
        # 2. (W/2, -H/2)   bottom-right
        # 3. (W/2, -cut_h/2)  start of right cutout (bottom)
        # 4. (W/2 - L_right, -cut_h/2)  right cutout inner-bottom
        # 5. (W/2 - L_right, +cut_h/2)  right cutout inner-top
        # 6. (W/2, +cut_h/2)  end of right cutout (top)
        # 7. (W/2, H/2)    top-right
        # 8. (-W/2, H/2)   top-left
        # 9. (-W/2, +cut_h/2)  start of left cutout (top)
        # 10. (-W/2 + L_left, +cut_h/2)  left cutout inner-top
        # 11. (-W/2 + L_left, -cut_h/2)  left cutout inner-bottom
        # 12. (-W/2, -cut_h/2)  end of left cutout (bottom)
        # back to 1.
    
        # --- Step 1: Build the 2D profile as a closed wire ---
        pts = [
            (-W/2,       -H/2),          # 1 bottom-left
            ( W/2,       -H/2),          # 2 bottom-right
            ( W/2,       -cut_h/2),      # 3 right cutout bottom-outer
            ( W/2 - L_right, -cut_h/2), # 4 right cutout bottom-inner
            ( W/2 - L_right,  cut_h/2), # 5 right cutout top-inner
            ( W/2,        cut_h/2),      # 6 right cutout top-outer
            ( W/2,        H/2),          # 7 top-right
            (-W/2,        H/2),          # 8 top-left
            (-W/2,        cut_h/2),      # 9 left cutout top-outer
            (-W/2 + L_left,  cut_h/2),  # 10 left cutout top-inner
            (-W/2 + L_left, -cut_h/2),  # 11 left cutout bottom-inner
            (-W/2,       -cut_h/2),      # 12 left cutout bottom-outer
        ]
    
        # Build the profile using Workplane lineTo
        profile = cq.Workplane("XY")
        profile = profile.moveTo(pts[0][0], pts[0][1])
        for p in pts[1:]:
            profile = profile.lineTo(p[0], p[1])
        profile = profile.close()
    
        # --- Debug: Step 1 ---
        wire = profile.vals()[0]
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        print(f"[Step 1 - Profile] Number of wires on stack: {profile.size()}")
        print(f"[Step 1 - Profile] Expected 1 closed wire")
        print(f"[Step 1 - Profile] {'PASS' if profile.size() == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected: x={W:.2f}, y={H:.2f}, z={depth:.2f}")
        print(f"[Step 2 - Extrude] xlen match: {'PASS' if abs(bb.xlen - W) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen match: {'PASS' if abs(bb.ylen - H) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen match: {'PASS' if abs(bb.zlen - depth) < 0.01 else 'MISMATCH'}")
    
        # Volume calculation:
        # Full rectangle area = W * H = 60 * 20 = 1200
        # Left cutout area = L_left * cut_h = 15 * 10 = 150
        # Right cutout area = L_right * cut_h = 5 * 10 = 50
        # Net area = 1200 - 150 - 50 = 1000
        # Volume = 1000 * depth = 1000 * 5 = 5000
        expected_area = W * H - L_left * cut_h - L_right * cut_h
        expected_vol  = expected_area * depth
        actual_vol    = result.val().Volume()
        print(f"\n[Step 2 - Volume] Expected area: {expected_area:.2f}, Expected volume: {expected_vol:.2f}")
        print(f"[Step 2 - Volume] Actual volume: {actual_vol:.2f}")
        print(f"[Step 2 - Volume] {'PASS' if abs(actual_vol - expected_vol) < 0.1 else 'MISMATCH'}")
    
        # Face count:
        # The profile has 12 edges → 12 side faces + 1 top + 1 bottom = 14 faces
        face_count = result.faces().size()
        print(f"\n[Step 2 - Faces] Face count: {face_count} (expected 14)")
        print(f"[Step 2 - Faces] {'PASS' if face_count == 14 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - W) < TOL, f"X extent: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Y extent: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - depth) < TOL, f"Z extent: expected {depth}, got {bb.zlen}"
    
        # Width is 3× height
        assert abs(bb.xlen / bb.ylen - 3.0) < TOL, f"Width should be 3x height: ratio={bb.xlen/bb.ylen}"
    
        # Volume
        expected_vol = (W * H - L_left * cut_h - L_right * cut_h) * depth
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 0.1, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Left cutout is 3× longer than right cutout
        assert abs(L_left / L_right - 3.0) < TOL, f"Left cutout should be 3x right: ratio={L_left/L_right}"
    
        # Face count: 12 side faces + 2 caps = 14
        assert result.faces().size() == 14, f"Face count: expected 14, got {result.faces().size()}"
    
        # All faces should be planar (no cylinders)
        assert result.faces("%Plane").size() == 14, f"All faces should be planar, got {result.faces('%Plane').size()}"
    
        # Check cutout geometry via point containment
        solid = result.val()
        # Point inside left cutout region (should be OUTSIDE the solid)
        left_cut_point = (-W/2 + L_left/2, 0.0, depth/2)
        assert not solid.isInside(left_cut_point), f"Left cutout region should be empty at {left_cut_point}"
    
        # Point inside right cutout region (should be OUTSIDE the solid)
        right_cut_point = (W/2 - L_right/2, 0.0, depth/2)
        assert not solid.isInside(right_cut_point), f"Right cutout region should be empty at {right_cut_point}"
    
        # Point in the solid body (center, away from cutouts)
        center_point = (0.0, 0.0, depth/2)
        assert solid.isInside(center_point), f"Center of solid should be inside at {center_point}"
    
        # Point in top strip (above cutout height, should be inside)
        top_strip_point = (0.0, H/2 - 2.0, depth/2)
        assert solid.isInside(top_strip_point), f"Top strip should be inside at {top_strip_point}"
    
        print("\n[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00999126/gpt_generated.stl')
