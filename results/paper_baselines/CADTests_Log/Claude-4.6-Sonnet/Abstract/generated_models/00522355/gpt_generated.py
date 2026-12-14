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
        outer_radius = 30.0
        inner_radius = 25.0
        cyl_height   = 60.0
        cap_thickness = 5.0
        tiny_hole_dia = 4.0   # diameter of the tiny center hole
    
        # --- Step 1: Large hollow cylinder (tube wall) ---
        # Draw an annular ring on XY plane and extrude upward
        # Outer circle minus inner circle = ring profile
        hollow_cyl = (
            cq.Workplane("XY")
            .circle(outer_radius)          # outer circle
            .circle(inner_radius)          # inner circle (creates hole in profile)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hollow_cyl.val().BoundingBox()
        vol1 = hollow_cyl.val().Volume()
        expected_vol1 = math.pi * (outer_radius**2 - inner_radius**2) * cyl_height
        face_count1 = hollow_cyl.faces().size()
        cyl_faces1  = hollow_cyl.faces("%Cylinder").size()
        print(f"[Step 1 - Hollow Cylinder] BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Hollow Cylinder] Expected BBox: {2*outer_radius:.2f} x {2*outer_radius:.2f} x {cyl_height:.2f}")
        print(f"[Step 1 - Hollow Cylinder] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Hollow Cylinder] Total faces: {face_count1}, Cylindrical faces: {cyl_faces1}")
        print(f"[Step 1 - Hollow Cylinder] {'PASS' if abs(bb1.zlen - cyl_height) < 0.1 and abs(vol1 - expected_vol1) < 1.0 else 'MISMATCH'}")
    
        # --- Step 2: Bottom cap (solid disk closing the bottom) ---
        # Create a solid disk at z=0 (bottom of the cylinder) with outer_radius
        # and thickness = cap_thickness, extruded downward (or placed below z=0)
        # We'll place the cap from z=-cap_thickness to z=0
        bottom_cap = (
            cq.Workplane("XY")
            .circle(outer_radius)
            .extrude(cap_thickness, combine=False)   # separate solid first
        )
    
        # Move the cap downward so it sits at z=-cap_thickness to z=0
        bottom_cap_solid = bottom_cap.val().translate((0, 0, -cap_thickness))
    
        # --- Debug: Step 2 (before union) ---
        bb2 = bottom_cap_solid.BoundingBox()
        vol2 = bottom_cap_solid.Volume()
        expected_vol2 = math.pi * outer_radius**2 * cap_thickness
        print(f"[Step 2 - Bottom Cap] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Bottom Cap] Expected BBox: {2*outer_radius:.2f} x {2*outer_radius:.2f} x {cap_thickness:.2f}")
        print(f"[Step 2 - Bottom Cap] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Bottom Cap] {'PASS' if abs(bb2.zlen - cap_thickness) < 0.1 and abs(vol2 - expected_vol2) < 1.0 else 'MISMATCH'}")
    
        # Union the hollow cylinder with the bottom cap
        result = hollow_cyl.union(cq.Workplane("XY").add(bottom_cap_solid))
    
        # --- Debug: Step 2 (after union) ---
        bb2u = result.val().BoundingBox()
        vol2u = result.val().Volume()
        expected_vol2u = expected_vol1 + expected_vol2
        print(f"[Step 2 - After Union] BBox: x={bb2u.xlen:.2f}, y={bb2u.ylen:.2f}, z={bb2u.zlen:.2f}")
        print(f"[Step 2 - After Union] Expected z span: {cyl_height + cap_thickness:.2f}")
        print(f"[Step 2 - After Union] Volume: {vol2u:.2f}, Expected ~{expected_vol2u:.2f}")
        print(f"[Step 2 - After Union] {'PASS' if abs(bb2u.zlen - (cyl_height + cap_thickness)) < 0.1 else 'MISMATCH: z height wrong'}")
    
        # --- Step 3: Tiny hollow circle (hole) in the middle of the bottom cap ---
        # Cut a small through-hole at the center of the bottom cap
        # The bottom cap spans z=-cap_thickness to z=0
        # We cut from the bottom face upward through the cap
        result = (
            result
            .faces("<Z")          # select the bottom face (min Z)
            .workplane()          # workplane at the bottom
            .hole(tiny_hole_dia)  # drill a hole of given diameter through
        )
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        tiny_hole_vol = math.pi * (tiny_hole_dia / 2)**2 * cap_thickness
        expected_vol3 = expected_vol2u - tiny_hole_vol
        cyl_faces3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - Tiny Hole] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Tiny Hole] Volume: {vol3:.2f}, Expected ~{expected_vol3:.2f}")
        print(f"[Step 3 - Tiny Hole] Cylindrical faces: {cyl_faces3} (expect >= 3: outer wall, inner wall, tiny hole)")
        print(f"[Step 3 - Tiny Hole] {'PASS' if abs(vol3 - expected_vol3) < 2.0 else 'MISMATCH: volume wrong after hole'}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        final_bb = result.val().BoundingBox()
        assert abs(final_bb.xlen - 2 * outer_radius) < TOL, \
            f"X span: expected {2*outer_radius}, got {final_bb.xlen}"
        assert abs(final_bb.ylen - 2 * outer_radius) < TOL, \
            f"Y span: expected {2*outer_radius}, got {final_bb.ylen}"
        assert abs(final_bb.zlen - (cyl_height + cap_thickness)) < TOL, \
            f"Z span: expected {cyl_height + cap_thickness}, got {final_bb.zlen}"
    
        # Volume check: tube wall + cap disk - tiny hole
        final_vol = result.val().Volume()
        expected_final_vol = (
            math.pi * (outer_radius**2 - inner_radius**2) * cyl_height  # tube wall
            + math.pi * outer_radius**2 * cap_thickness                  # bottom cap
            - math.pi * (tiny_hole_dia / 2)**2 * cap_thickness           # minus tiny hole
        )
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.02, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {final_vol:.2f}"
    
        # Cylindrical faces: outer wall, inner wall, tiny hole = at least 3
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count >= 3, \
            f"Cylindrical faces: expected >= 3, got {cyl_face_count}"
    
        # The bottom face should exist at z = -(cap_thickness)
        assert abs(final_bb.zmin - (-cap_thickness)) < TOL, \
            f"Z min: expected {-cap_thickness}, got {final_bb.zmin}"
    
        # The top of the model should be at z = cyl_height
        assert abs(final_bb.zmax - cyl_height) < TOL, \
            f"Z max: expected {cyl_height}, got {final_bb.zmax}"
    
        # Center of bounding box should be near (0, 0, ...)
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected ~0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected ~0, got {center.y}"
    
        # The tiny hole: a point at the center bottom should NOT be inside the solid
        # (it's a hole, so the very center of the bottom cap is hollow)
        center_bottom_point = (0, 0, -cap_thickness / 2)
        is_inside = result.val().isInside(center_bottom_point)
        assert not is_inside, \
            f"Center of bottom cap should be hollow (tiny hole), but isInside returned True"
    
        # A point in the wall of the cylinder should be inside
        wall_point = (outer_radius - 1, 0, cyl_height / 2)
        assert result.val().isInside(wall_point), \
            f"Point in cylinder wall should be inside solid, but isInside returned False"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00522355/gpt_generated.stl')
