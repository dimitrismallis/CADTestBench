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
        side = 40.0       # square side length
        radius = 20.0     # quarter-circle cutout radius
        height = 10.0     # extrusion height
    
        # --- Step 1: Draw the 2D profile using the Fluent API ---
        # Square occupies (0,0) to (40,40) in XY plane.
        # Top-right corner is at (40,40).
        # The circular cutout is a quarter circle of radius 20 centered at (40,40).
        # Arc goes from (40, 20) to (20, 40) — curving inward (concave).
        #
        # Trace the outline:
        # Start at (0, 0)
        # → line to (40, 0)   [bottom edge]
        # → line to (40, 20)  [right edge, partial — stops where arc begins]
        # → arc to (20, 40)   [quarter-circle cutout, center at (40,40), concave]
        # → line to (0, 40)   [top edge, partial]
        # → close back to (0, 0) [left edge]
        #
        # radiusArc sign: positive radius = arc center is to the LEFT of travel direction.
        # Travel direction from (40,20) to (20,40) is roughly (-1, 1)/sqrt(2).
        # Left of that is (-1,-1)/sqrt(2), pointing toward (20,0) — NOT toward (40,40).
        # Right of that is (1,1)/sqrt(2), pointing toward (40,40) — the center we want.
        # So center is to the RIGHT → negative radius.
        # But the previous attempt with negative radius gave wrong volume.
        # Let's try positive radius this time.
    
        result = (
            cq.Workplane("XY")
            .moveTo(0, 0)
            .lineTo(side, 0)
            .lineTo(side, side - radius)
            .radiusArc((side - radius, side), radius)   # positive radius
            .lineTo(0, side)
            .close()
            .extrude(height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Extrude] Expected: x={side:.2f}, y={side:.2f}, z={height:.2f}")
    
        # Volume: square area minus quarter-circle area, times height
        square_area = side * side
        quarter_circle_area = math.pi * radius**2 / 4
        expected_area = square_area - quarter_circle_area
        expected_vol = expected_area * height
        actual_vol = result.val().Volume()
        print(f"[Step 1 - Extrude] Volume: {actual_vol:.4f}")
        print(f"[Step 1 - Extrude] Expected volume: {expected_vol:.4f}")
        vol_diff_pct = abs(actual_vol - expected_vol) / expected_vol * 100
        print(f"[Step 1 - Extrude] Volume diff: {vol_diff_pct:.3f}%")
        print(f"[Step 1 - Extrude] {'PASS' if vol_diff_pct < 1.0 else 'MISMATCH: volume wrong'}")
    
        face_count = result.faces().size()
        print(f"[Step 1 - Extrude] Face count: {face_count}")
        print(f"[Step 1 - Extrude] Expected face count: 7")
        print(f"[Step 1 - Extrude] {'PASS' if face_count == 7 else 'MISMATCH: face count wrong'}")
    
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 1 - Extrude] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 1 - Extrude] {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Debug: Check bounding box details ---
        print(f"[Step 1 - BBox] xmin={bb.xmin:.2f}, xmax={bb.xmax:.2f}")
        print(f"[Step 1 - BBox] ymin={bb.ymin:.2f}, ymax={bb.ymax:.2f}")
        print(f"[Step 1 - BBox] zmin={bb.zmin:.2f}, zmax={bb.zmax:.2f}")
        print(f"[Step 1 - BBox] x span PASS: {abs(bb.xlen - side) < 0.1}")
        print(f"[Step 1 - BBox] y span PASS: {abs(bb.ylen - side) < 0.1}")
        print(f"[Step 1 - BBox] z span PASS: {abs(bb.zlen - height) < 0.1}")
    
        # --- Step 2: Verify the arc is concave (cutout, not convex bump) ---
        solid = result.val()
        inside_pt = solid.isInside((10, 10, 5))
        outside_pt = solid.isInside((35, 35, 5))
        print(f"[Step 2 - Containment] Point (10,10,5) inside solid: {inside_pt} (expected: True)")
        print(f"[Step 2 - Containment] Point (35,35,5) inside solid: {outside_pt} (expected: False)")
        print(f"[Step 2 - Containment] {'PASS' if inside_pt and not outside_pt else 'MISMATCH: containment wrong'}")
    
        # Additional containment checks
        pt_top_left = solid.isInside((5, 35, 5))
        pt_bot_right = solid.isInside((35, 5, 5))
        print(f"[Step 2 - Containment] Point (5,35,5) inside solid: {pt_top_left} (expected: True)")
        print(f"[Step 2 - Containment] Point (35,5,5) inside solid: {pt_bot_right} (expected: True)")
    
        # --- Step 3: Alternative approach if radiusArc gives wrong result ---
        # Check if the arc is going the right way by checking volume
        # If volume is wrong, we need to use threePointArc instead
        if abs(actual_vol - expected_vol) / expected_vol > 0.01:
            print("[Step 3] radiusArc gave wrong result, trying threePointArc approach...")
            # The midpoint of the arc at 45 degrees from center (40,40):
            # mid = (40 - 20*cos(45), 40 - 20*sin(45)) = (40-14.14, 40-14.14) = (25.86, 25.86)
            arc_mid_x = side - radius * math.cos(math.pi / 4)
            arc_mid_y = side - radius * math.sin(math.pi / 4)
            print(f"[Step 3] Arc midpoint: ({arc_mid_x:.4f}, {arc_mid_y:.4f})")
    
            result = (
                cq.Workplane("XY")
                .moveTo(0, 0)
                .lineTo(side, 0)
                .lineTo(side, side - radius)
                .threePointArc((arc_mid_x, arc_mid_y), (side - radius, side))
                .lineTo(0, side)
                .close()
                .extrude(height)
            )
    
            bb = result.val().BoundingBox()
            actual_vol2 = result.val().Volume()
            vol_diff_pct2 = abs(actual_vol2 - expected_vol) / expected_vol * 100
            print(f"[Step 3 - threePointArc] Volume: {actual_vol2:.4f} (expected: {expected_vol:.4f})")
            print(f"[Step 3 - threePointArc] Volume diff: {vol_diff_pct2:.3f}%")
            print(f"[Step 3 - threePointArc] BBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
            face_count2 = result.faces().size()
            cyl_faces2 = result.faces("%Cylinder").size()
            print(f"[Step 3 - threePointArc] Face count: {face_count2}, Cyl faces: {cyl_faces2}")
            solid2 = result.val()
            inside2 = solid2.isInside((10, 10, 5))
            outside2 = solid2.isInside((35, 35, 5))
            print(f"[Step 3 - threePointArc] (10,10,5) inside: {inside2}, (35,35,5) inside: {outside2}")
            print(f"[Step 3 - threePointArc] {'PASS' if vol_diff_pct2 < 1.0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - side) < TOL, f"X span: expected {side}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - side) < TOL, f"Y span: expected {side}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, f"Z span: expected {height}, got {bb.zlen:.4f}"
    
        # Volume check: (square - quarter circle) * height
        square_area = side * side
        quarter_circle_area = math.pi * radius**2 / 4
        expected_vol = (square_area - quarter_circle_area) * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 7 faces total
        assert result.faces().size() == 7, \
            f"Face count: expected 7, got {result.faces().size()}"
    
        # Exactly 1 cylindrical face (the arc cutout wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Containment checks
        solid = result.val()
        assert solid.isInside((10, 10, 5)), \
            "Point (10,10,5) should be inside the solid"
        assert not solid.isInside((35, 35, 5)), \
            "Point (35,35,5) should be outside the solid (in the cutout)"
        assert not solid.isInside((38, 38, 5)), \
            "Point (38,38,5) should be outside the solid (in the cutout)"
        assert solid.isInside((5, 35, 5)), \
            "Point (5,35,5) should be inside the solid (top-left region)"
        assert solid.isInside((35, 5, 5)), \
            "Point (35,5,5) should be inside the solid (bottom-right region)"
    
        # Point near corner of cutout (inside the removed quarter circle)
        cutout_test = (side - radius * math.cos(math.pi/4) + 5,
                       side - radius * math.sin(math.pi/4) + 5, 5)
        print(f"[Final] Cutout test point: {cutout_test}")
        assert not solid.isInside(cutout_test), \
            f"Point {cutout_test} should be outside (in the cutout region)"
    
        print("\n[Final Verification] All assertions PASSED!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00685823/gpt_generated.stl')
