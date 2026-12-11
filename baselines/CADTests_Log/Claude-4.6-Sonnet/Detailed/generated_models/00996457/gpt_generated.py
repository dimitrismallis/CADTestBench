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
        # --- Parameters ---
        r_large = 0.489821
        r_small = 0.319623
        offset   = 0.260308
        cx_left  = -offset / 2   # -0.130154
        cx_right = +offset / 2   # +0.130154
        height   = 0.006808
    
        print(f"[Params] r_large={r_large}, r_small={r_small}, offset={offset}")
        print(f"[Params] cx_left={cx_left:.6f}, cx_right={cx_right:.6f}, height={height}")
    
        # --- Step 1: Build the 2D sketch ---
        # Union of two large circles, then subtract union of two small circles
        s = (
            cq.Sketch()
            # Large circle at left center (additive)
            .push([(cx_left, 0)])
            .circle(r_large, mode="a")
            # Large circle at right center (additive)
            .push([(cx_right, 0)])
            .circle(r_large, mode="a")
            # Small circle at left center (subtractive)
            .push([(cx_left, 0)])
            .circle(r_small, mode="s")
            # Small circle at right center (subtractive)
            .push([(cx_right, 0)])
            .circle(r_small, mode="s")
        )
    
        # --- Debug: Step 1 ---
        print(f"[Step 1 - Sketch] Sketch created successfully")
    
        # --- Step 2: Extrude the sketch ---
        result = cq.Workplane("XY").placeSketch(s).extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.4f}, {bb.xmax:.4f}] len={bb.xlen:.4f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.4f}, {bb.ymax:.4f}] len={bb.ylen:.4f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.4f}, {bb.zmax:.4f}] len={bb.zlen:.6f}")
    
        # Expected bounding box:
        x_min_exp = cx_left - r_large
        x_max_exp = cx_right + r_large
        x_len_exp = x_max_exp - x_min_exp   # offset + 2*r_large
        y_len_exp = 2 * r_large
        z_len_exp = height
    
        print(f"[Step 2 - Extrude] Expected X range: [{x_min_exp:.4f}, {x_max_exp:.4f}], len={x_len_exp:.4f}")
        print(f"[Step 2 - Extrude] Expected Y len: {y_len_exp:.4f}")
        print(f"[Step 2 - Extrude] Expected Z len: {z_len_exp:.6f}")
    
        tol = 0.01
        x_ok = abs(bb.xlen - x_len_exp) < tol
        y_ok = abs(bb.ylen - y_len_exp) < tol
        z_ok = abs(bb.zlen - z_len_exp) < 0.001
        print(f"[Step 2 - Extrude] X {'PASS' if x_ok else 'MISMATCH'}, Y {'PASS' if y_ok else 'MISMATCH'}, Z {'PASS' if z_ok else 'MISMATCH'}")
    
        # Volume estimate:
        # Area of union of two large circles minus area of union of two small circles
        def circle_intersection_area(r, d):
            """Intersection area of two circles with same radius r, center distance d."""
            if d >= 2 * r:
                return 0.0
            return 2 * r**2 * math.acos(d / (2 * r)) - (d / 2) * math.sqrt(4 * r**2 - d**2)
    
        d = offset  # distance between centers = 0.260308
        area_large_union = 2 * math.pi * r_large**2 - circle_intersection_area(r_large, d)
        area_small_union = 2 * math.pi * r_small**2 - circle_intersection_area(r_small, d)
        area_net = area_large_union - area_small_union
        vol_exp = area_net * height
    
        actual_vol = result.val().Volume()
        print(f"[Step 2 - Extrude] Volume: actual={actual_vol:.6f}, expected={vol_exp:.6f}")
        vol_ok = abs(actual_vol - vol_exp) / vol_exp < 0.05
        print(f"[Step 2 - Extrude] Volume {'PASS' if vol_ok else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
    
        # --- Debug: verify test points before assertions ---
        # We need a point that is:
        #   (a) inside the right large circle  (dist from cx_right < r_large)
        #   (b) outside the right small circle (dist from cx_right > r_small)
        #   (c) outside the left  small circle (dist from cx_left  > r_small)
        # Use a point far along +x from cx_right, between r_small and r_large
        # x = cx_right + 0.9 * r_large
        test_x = cx_right + 0.9 * r_large
        dist_from_right = abs(test_x - cx_right)   # = 0.9 * r_large
        dist_from_left  = abs(test_x - cx_left)    # = cx_right - cx_left + 0.9*r_large = offset + 0.9*r_large
        print(f"[Debug test point] test_x={test_x:.6f}")
        print(f"[Debug test point] dist_from_right={dist_from_right:.6f} (need < r_large={r_large:.6f} and > r_small={r_small:.6f})")
        print(f"[Debug test point] dist_from_left={dist_from_left:.6f}  (need > r_small={r_small:.6f})")
        inside_right_large = dist_from_right < r_large
        outside_right_small = dist_from_right > r_small
        outside_left_small  = dist_from_left  > r_small
        print(f"[Debug test point] inside_right_large={inside_right_large}, outside_right_small={outside_right_small}, outside_left_small={outside_left_small}")
        print(f"[Debug test point] Valid annular point: {'YES' if (inside_right_large and outside_right_small and outside_left_small) else 'NO'}")
    
        # Hole test point: center of left small circle — should be outside the solid
        hole_x = cx_left
        dist_hole_from_left  = 0.0   # exactly at left center
        dist_hole_from_right = abs(hole_x - cx_right)  # = offset
        print(f"[Debug hole point] hole_x={hole_x:.6f}")
        print(f"[Debug hole point] dist_from_left={dist_hole_from_left:.6f} (< r_small={r_small:.6f} → inside left hole)")
        print(f"[Debug hole point] dist_from_right={dist_hole_from_right:.6f} vs r_small={r_small:.6f}")
        inside_left_small  = dist_hole_from_left  < r_small   # True → it's in the hole
        inside_right_small = dist_hole_from_right < r_small   # check if also in right hole
        print(f"[Debug hole point] inside_left_small={inside_left_small}, inside_right_small={inside_right_small}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - x_len_exp) < TOL, \
            f"X length: expected {x_len_exp:.4f}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - y_len_exp) < TOL, \
            f"Y length: expected {y_len_exp:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < 0.001, \
            f"Z length (height): expected {height:.6f}, got {bb.zlen:.6f}"
    
        # Z range: should go from 0 to height
        assert abs(bb.zmin) < 0.001, \
            f"Z min: expected ~0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - height) < 0.001, \
            f"Z max: expected {height:.6f}, got {bb.zmax:.6f}"
    
        # Volume check (within 5%)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - vol_exp) / vol_exp < 0.05, \
            f"Volume: expected ~{vol_exp:.6f}, got {actual_vol:.6f}"
    
        # Should have cylindrical faces (from the circular profiles)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, \
            f"Expected at least 2 cylindrical faces (outer arcs), got {cyl_faces}"
    
        # Should have at least 2 planar faces (top and bottom)
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 2, \
            f"Expected at least 2 planar faces (top/bottom), got {planar_faces}"
    
        # The shape should be symmetric about x=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected ~0 (symmetric), got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y: expected ~0 (symmetric), got {com.y:.4f}"
        assert abs(com.z - height / 2) < 0.001, \
            f"Center of mass Z: expected {height/2:.6f}, got {com.z:.6f}"
    
        # Point inside the annular region (outside both small circles, inside right large circle)
        # x = cx_right + 0.9 * r_large  →  dist from cx_right = 0.9*r_large > r_small, < r_large
        test_pt_inside = cq.Vector(cx_right + 0.9 * r_large, 0, height / 2)
        assert result.val().isInside(test_pt_inside), \
            f"Point {test_pt_inside} should be inside the annular region (between r_small and r_large from cx_right)"
    
        # Point at center of left small circle should be OUTSIDE the solid (it's a hole)
        test_pt_hole = cq.Vector(cx_left, 0, height / 2)
        assert not result.val().isInside(test_pt_hole), \
            f"Point {test_pt_hole} should be outside the solid (inside the left hole)"
    
        # Point at center of right small circle should also be OUTSIDE the solid (it's a hole)
        test_pt_hole2 = cq.Vector(cx_right, 0, height / 2)
        assert not result.val().isInside(test_pt_hole2), \
            f"Point {test_pt_hole2} should be outside the solid (inside the right hole)"
    
        print("[Final verification] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00996457/gpt_generated.stl')
