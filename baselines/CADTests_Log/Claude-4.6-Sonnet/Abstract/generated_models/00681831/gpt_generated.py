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
        R = 20.0          # circle radius
        extrude_h = 10.0  # extrusion height
    
        # Trapezoid cutout parameters (at top of circle, symmetric about Y-axis)
        # The trapezoid is an isosceles trapezoid with:
        # - wider edge (top) at y = 18, width = 8
        # - narrower edge (bottom) at y = 12, width = 4
        # All corners are inside the circle (verified: max dist = 18.44 < 20)
        y_top = 18.0
        y_bot = 12.0
        trap_top_w = 8.0
        trap_bot_w = 4.0
        trap_h = y_top - y_bot  # 6.0
    
        x_top_r = trap_top_w / 2    # +4.0
        x_top_l = -trap_top_w / 2   # -4.0
        x_bot_r = trap_bot_w / 2    # +2.0
        x_bot_l = -trap_bot_w / 2   # -2.0
    
        print(f"[Params] R={R}, extrude_h={extrude_h}")
        print(f"[Params] Trapezoid: top=({x_top_l},{y_top}) to ({x_top_r},{y_top}), bot=({x_bot_l},{y_bot}) to ({x_bot_r},{y_bot})")
        print(f"[Params] Top corner dist: {math.sqrt(x_top_r**2 + y_top**2):.3f} (must < {R})")
        print(f"[Params] Bot corner dist: {math.sqrt(x_bot_r**2 + y_bot**2):.3f} (must < {R})")
    
        # --- Step 1: Create the full cylinder ---
        cylinder = cq.Workplane("XY").circle(R).extrude(extrude_h)
    
        # --- Debug: Step 1 ---
        bb1 = cylinder.val().BoundingBox()
        vol1 = cylinder.val().Volume()
        circle_vol = math.pi * R**2 * extrude_h
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Cylinder] Volume: {vol1:.3f} (expected: {circle_vol:.3f})")
        print(f"[Step 1 - Cylinder] {'PASS' if abs(vol1 - circle_vol)/circle_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Faces: {cylinder.faces().size()} (expected: 3)")
    
        # --- Step 2: Create the trapezoid prism (cutter) ---
        # Draw the trapezoid as a closed wire on XY plane, then extrude it
        trap_cutter = (
            cq.Workplane("XY")
            .moveTo(x_top_l, y_top)
            .lineTo(x_top_r, y_top)
            .lineTo(x_bot_r, y_bot)
            .lineTo(x_bot_l, y_bot)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = trap_cutter.val().BoundingBox()
        vol2 = trap_cutter.val().Volume()
        trap_area = 0.5 * (trap_top_w + trap_bot_w) * trap_h
        trap_vol_expected = trap_area * extrude_h
        print(f"[Step 2 - Cutter] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Cutter] Volume: {vol2:.3f} (expected: {trap_vol_expected:.3f})")
        print(f"[Step 2 - Cutter] {'PASS' if abs(vol2 - trap_vol_expected)/trap_vol_expected < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Cutter] Faces: {trap_cutter.faces().size()} (expected: 6 for prism)")
    
        # --- Step 3: Cut the trapezoid from the cylinder ---
        result = cylinder.cut(trap_cutter)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = circle_vol - trap_vol_expected
        print(f"[Step 3 - Cut] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 3 - Cut] Volume: {vol:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 3 - Cut] Volume PASS/MISMATCH: {'PASS' if abs(vol - expected_vol)/expected_vol < 0.02 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 3 - Cut] Total faces: {face_count}")
        print(f"[Step 3 - Cut] Cylindrical faces: {cyl_faces}")
        print(f"[Step 3 - Cut] Planar faces: {plane_faces}")
        # Expected faces:
        # - 1 cylindrical outer surface (arc, not full circle)
        # - 1 bottom flat face (annular with trapezoid hole)
        # - 1 top flat face (annular with trapezoid hole)
        # - 4 trapezoid side walls (planar)
        # Total: ~7 faces
        print(f"[Step 3 - Cut] Face count check: {'PASS (>=7)' if face_count >= 7 else 'MISMATCH'}")
    
        print(f"[Step 3 - BBox] xmin={bb.xmin:.3f}, xmax={bb.xmax:.3f}")
        print(f"[Step 3 - BBox] ymin={bb.ymin:.3f}, ymax={bb.ymax:.3f}")
        print(f"[Step 3 - BBox] zmin={bb.zmin:.3f}, zmax={bb.zmax:.3f}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box: full circle diameter in X and Y (trapezoid is internal)
        assert abs(bb.xlen - 2*R) < TOL, f"X span: expected ~{2*R}, got {bb.xlen:.3f}"
        assert abs(bb.ylen - 2*R) < TOL, f"Y span: expected ~{2*R}, got {bb.ylen:.3f}"
        assert abs(bb.zlen - extrude_h) < 0.1, f"Z span: expected {extrude_h}, got {bb.zlen:.3f}"
    
        # Volume: less than full cylinder, close to expected
        assert vol < circle_vol, f"Volume should be less than full cylinder ({circle_vol:.1f}), got {vol:.1f}"
        assert abs(vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.1f}, got {vol:.1f}"
    
        # Face counts
        assert face_count >= 7, f"Expected at least 7 faces, got {face_count}"
        assert cyl_faces >= 1, f"Expected at least 1 cylindrical face, got {cyl_faces}"
        assert plane_faces >= 6, f"Expected at least 6 planar faces, got {plane_faces}"
    
        # Point inside trapezoid region should NOT be inside solid
        trap_mid_y = (y_top + y_bot) / 2   # 15.0
        trap_mid_x = 0.0
        trap_mid_z = extrude_h / 2          # 5.0
        solid = result.val()
        point_in_trap = cq.Vector(trap_mid_x, trap_mid_y, trap_mid_z)
        is_inside = solid.isInside(point_in_trap)
        print(f"[Final] Point in trapezoid ({trap_mid_x},{trap_mid_y},{trap_mid_z}) isInside: {is_inside} (expected False)")
        assert not is_inside, f"Point in trapezoid cutout should NOT be inside solid, but isInside={is_inside}"
    
        # Point well inside the circle body (away from trapezoid) should be inside
        point_in_circle = cq.Vector(0.0, -10.0, extrude_h / 2)
        is_inside_circle = solid.isInside(point_in_circle)
        print(f"[Final] Point in circle body (0,-10,5) isInside: {is_inside_circle} (expected True)")
        assert is_inside_circle, f"Point inside circle body should be inside solid, but isInside={is_inside_circle}"
    
        # Z extents
        assert abs(bb.zmin) < 0.1, f"Z min should be ~0, got {bb.zmin:.3f}"
        assert abs(bb.zmax - extrude_h) < 0.1, f"Z max should be ~{extrude_h}, got {bb.zmax:.3f}"
    
        # Symmetry: center of mass should be near x=0 (symmetric about Y-axis)
        com = cq.Shape.centerOfMass(solid)
        print(f"[Final] Center of mass: ({com.x:.3f}, {com.y:.3f}, {com.z:.3f})")
        assert abs(com.x) < 0.1, f"Center of mass X should be ~0 (symmetric), got {com.x:.3f}"
        assert abs(com.z - extrude_h/2) < 0.1, f"Center of mass Z should be ~{extrude_h/2}, got {com.z:.3f}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00681831/gpt_generated.stl')
