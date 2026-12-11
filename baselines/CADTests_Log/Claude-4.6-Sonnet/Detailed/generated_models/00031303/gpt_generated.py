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
        rect_width = 0.75
        rect_height = 0.75
        semicircle_radius = 0.75 / 2  # = 0.375
        extrude_height = 0.16071
        hole_diameter = 0.267857
        hole_radius = hole_diameter / 2
    
        # --- Step 1: Build the 2D profile (rectangle + semicircle) ---
        # Strategy: draw the closed profile as a wire, then extrude
        # Rectangle spans x: [-0.375, 0.375], y: [0, 0.75]
        # Semicircle centered at (0, 0), radius 0.375, lower half (y <= 0)
        #
        # Profile outline (clockwise from top-left):
        # Start at top-left: (-0.375, 0.75)
        # -> top-right: (0.375, 0.75)
        # -> bottom-right of rect: (0.375, 0)
        # -> semicircle arc from (0.375, 0) through (0, -0.375) to (-0.375, 0)
        # -> back to top-left: (-0.375, 0.75)
    
        half_w = rect_width / 2  # 0.375
    
        profile = (
            cq.Workplane("XY")
            .moveTo(-half_w, rect_height)   # top-left
            .lineTo(half_w, rect_height)    # top-right
            .lineTo(half_w, 0)              # bottom-right of rect
            .threePointArc((0, -semicircle_radius), (-half_w, 0))  # semicircle arc
            .lineTo(-half_w, rect_height)   # back to top-left
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = profile.wires().size()
        print(f"[Step 1 - Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Profile] {'PASS' if wire_count >= 1 else 'MISMATCH: no wires found'}")
    
        # --- Step 2: Extrude the profile ---
        solid = profile.extrude(extrude_height)
    
        # --- Debug: Step 2 ---
        bb = solid.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Extrude] Expected: x~{rect_width:.5f}, y~{rect_height + semicircle_radius:.5f}, z~{extrude_height:.5f}")
        expected_xlen = rect_width
        expected_ylen = rect_height + semicircle_radius  # 0.75 + 0.375 = 1.125
        expected_zlen = extrude_height
        print(f"[Step 2 - Extrude] X: {'PASS' if abs(bb.xlen - expected_xlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Y: {'PASS' if abs(bb.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Z: {'PASS' if abs(bb.zlen - expected_zlen) < 0.01 else 'MISMATCH'}")
        vol = solid.val().Volume()
        print(f"[Step 2 - Extrude] Volume: {vol:.6f}")
        face_count = solid.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
    
        # --- Step 3: Add circular cutout at center of semicircle ---
        # Center of semicircle is at (0, 0) in XY, which is at the bottom of the rectangle
        # The hole goes through the full extrude height
        # We need to position the workplane at the top face (>Z) and cut down
        result = (
            solid
            .faces(">Z")
            .workplane()
            .moveTo(0, 0)   # center of workplane (which is projected from origin)
            .hole(hole_diameter, extrude_height)
        )
    
        # --- Debug: Step 3 ---
        bb2 = result.val().BoundingBox()
        print(f"[Step 3 - Hole] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        vol2 = result.val().Volume()
        print(f"[Step 3 - Hole] Volume after hole: {vol2:.6f}")
        hole_vol = math.pi * hole_radius**2 * extrude_height
        print(f"[Step 3 - Hole] Expected volume reduction (hole): {hole_vol:.6f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - Hole] Cylindrical faces: {cyl_faces} (expected >= 1)")
        print(f"[Step 3 - Hole] {'PASS' if cyl_faces >= 1 else 'MISMATCH: no cylindrical faces'}")
    
        # Check hole is at correct location by checking if center of semicircle is inside
        # The hole should make the point (0, 0, extrude_height/2) NOT inside the solid
        test_point_in_hole = (0, 0, extrude_height / 2)
        is_inside = result.val().isInside(test_point_in_hole)
        print(f"[Step 3 - Hole] Point {test_point_in_hole} inside solid: {is_inside} (expected: False - should be in hole)")
        print(f"[Step 3 - Hole] Hole location: {'PASS' if not is_inside else 'MISMATCH: point should be in hole'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - rect_width) < TOL, \
            f"X extent: expected {rect_width}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - (rect_height + semicircle_radius)) < TOL, \
            f"Y extent: expected {rect_height + semicircle_radius}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - extrude_height) < TOL, \
            f"Z extent: expected {extrude_height}, got {bb_final.zlen}"
    
        # Volume check: base solid minus hole
        # Base solid = rectangle area + semicircle area, extruded
        rect_area = rect_width * rect_height
        semi_area = math.pi * semicircle_radius**2 / 2
        base_vol = (rect_area + semi_area) * extrude_height
        hole_vol = math.pi * hole_radius**2 * extrude_height
        expected_vol = base_vol - hole_vol
        actual_vol = result.val().Volume()
        print(f"[Final] Expected volume: {expected_vol:.6f}, Actual volume: {actual_vol:.6f}")
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Cylindrical faces: at least 1 for the hole
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 1, \
            f"Cylindrical faces: expected >= 1, got {cyl_count}"
    
        # Hole is present: center of semicircle should NOT be inside solid
        assert not result.val().isInside((0, 0, extrude_height / 2)), \
            "Hole check failed: center of semicircle should be hollow"
    
        # The solid body should be present at a point clearly inside the tag body
        # e.g., at (0, 0.5, extrude_height/2) which is inside the rectangle part
        assert result.val().isInside((0, 0.5, extrude_height / 2)), \
            "Body check failed: point inside rectangle body should be solid"
    
        print("[Final] All assertions PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00031303/gpt_generated.stl')
