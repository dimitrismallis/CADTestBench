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
        pipe_length = 200.0   # along X axis
        outer_w     = 40.0    # outer width (Y)
        outer_h     = 40.0    # outer height (Z)
        wall_t      = 5.0     # wall thickness
        inner_w     = outer_w - 2 * wall_t   # 30mm
        inner_h     = outer_h - 2 * wall_t   # 30mm
    
        # --- Step 1: Create the outer rectangular solid ---
        outer = (
            cq.Workplane("XY")
            .box(pipe_length, outer_w, outer_h)
        )
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        vol = outer.val().Volume()
        expected_vol = pipe_length * outer_w * outer_h
        print(f"[Step 1 - Outer box] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Outer box] Expected: {pipe_length} x {outer_w} x {outer_h}")
        print(f"[Step 1 - Outer box] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Outer box] Faces: {outer.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Outer box] {'PASS' if abs(bb.xlen - pipe_length) < 0.01 and abs(bb.ylen - outer_w) < 0.01 and abs(bb.zlen - outer_h) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the inner cutout (hollow channel along X axis) ---
        # Cut a rectangular channel through the full length of the pipe
        result = (
            outer
            .faces(">X").workplane()
            .rect(inner_w, inner_h)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        outer_vol = pipe_length * outer_w * outer_h
        inner_vol = pipe_length * inner_w * inner_h
        expected_vol2 = outer_vol - inner_vol
        face_count = result.faces().size()
        print(f"[Step 2 - Hollow pipe] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Hollow pipe] Expected: {pipe_length} x {outer_w} x {outer_h}")
        print(f"[Step 2 - Hollow pipe] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Hollow pipe] Faces: {face_count} (expected: 10 — 4 outer sides + 2 outer ends + 4 inner channel faces)")
        print(f"[Step 2 - Hollow pipe] {'PASS' if abs(vol2 - expected_vol2) < 1.0 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hollow pipe] Dim check: {'PASS' if abs(bb2.xlen - pipe_length) < 0.01 and abs(bb2.ylen - outer_w) < 0.01 and abs(bb2.zlen - outer_h) < 0.01 else 'MISMATCH: bounding box wrong'}")
    
        # --- Debug: Step 2 — face type breakdown ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Hollow pipe] Planar faces: {planar_faces} (expected: 10 — all faces are planar for rectangular pipe)")
    
        # --- Debug: Step 2 — check hollow channel exists ---
        # The center of the pipe should be empty (not inside the solid)
        center_point = (0, 0, 0)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(center_point)
        print(f"[Step 2 - Hollow pipe] Center point inside solid: {is_inside} (expected: False — pipe is hollow)")
        print(f"[Step 2 - Hollow pipe] Hollow check: {'PASS' if not is_inside else 'MISMATCH: center should be hollow'}")
    
        # --- Debug: Step 2 — check wall material exists ---
        # A point in the wall (e.g., at x=0, y=17, z=0) should be inside the solid
        wall_point = (0, 17.0, 0)
        is_wall_inside = solid_shape.isInside(wall_point)
        print(f"[Step 2 - Hollow pipe] Wall point {wall_point} inside solid: {is_wall_inside} (expected: True — wall material)")
        print(f"[Step 2 - Hollow pipe] Wall check: {'PASS' if is_wall_inside else 'MISMATCH: wall point should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - pipe_length) < TOL, \
            f"Pipe length (X): expected {pipe_length}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - outer_w) < TOL, \
            f"Pipe width (Y): expected {outer_w}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - outer_h) < TOL, \
            f"Pipe height (Z): expected {outer_h}, got {bb_final.zlen:.4f}"
    
        # Volume check
        outer_vol_f = pipe_length * outer_w * outer_h
        inner_vol_f = pipe_length * inner_w * inner_h
        expected_vol_f = outer_vol_f - inner_vol_f
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol_f) < 1.0, \
            f"Volume: expected {expected_vol_f:.2f}, got {actual_vol:.2f}"
    
        # Face count check — rectangular pipe has 10 planar faces:
        # 4 outer side faces + 2 outer end faces (with rectangular holes) + 4 inner channel faces
        actual_faces = result.faces().size()
        assert actual_faces == 10, \
            f"Face count: expected 10, got {actual_faces}"
    
        # All faces should be planar (no curved surfaces in a rectangular pipe)
        planar_count = result.faces("%Plane").size()
        assert planar_count == 10, \
            f"Planar face count: expected 10, got {planar_count}"
    
        # Hollow check — center of pipe should NOT be inside the solid
        assert not result.val().isInside((0, 0, 0)), \
            "Center of pipe (0,0,0) should be hollow (not inside solid)"
    
        # Wall material check — a point in the wall should be inside the solid
        assert result.val().isInside((0, 17.0, 0)), \
            "Wall point (0, 17, 0) should be inside the solid (wall material)"
    
        # Symmetry check — center of mass should be at origin
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.4f}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z:.4f}"
    
        # Single solid check
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        print("\n[Final verification] All assertions PASSED ✓")
        print(f"  Pipe: {pipe_length}mm long, {outer_w}x{outer_h}mm outer, {inner_w}x{inner_h}mm inner, {wall_t}mm walls")
        print(f"  Volume: {actual_vol:.2f} mm³")
        print(f"  Faces: {actual_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670259/gpt_generated.stl')
