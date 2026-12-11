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
        length  = 0.75
        width   = 0.375
        height  = 0.015611
        hole_d  = 0.09375
        hole_r  = hole_d / 2.0          # 0.046875
        padding = 0.015625
    
        # Box is centered at origin:
        # X spans [-0.375, +0.375], Y spans [-0.1875, +0.1875]
        # "top right corner" = max X, max Y
        hole_x = (length / 2.0) - padding - hole_r   # 0.375 - 0.015625 - 0.046875 = 0.3125
        hole_y = (width  / 2.0) - padding - hole_r   # 0.1875 - 0.015625 - 0.046875 = 0.125
    
        # --- Step 1: Base rectangular box ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f} (expected: {expected_vol:.8f})")
        print(f"[Step 1 - Base box] Faces: {face_count} (expected: 6 for a plain box)")
        print(f"[Step 1 - Base box] X: {'PASS' if abs(bb.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base box] Y: {'PASS' if abs(bb.ylen - width)  < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base box] Z: {'PASS' if abs(bb.zlen - height) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 1 - Base box] Vol: {'PASS' if abs(vol - expected_vol) < 1e-8 else 'MISMATCH'}")
    
        # --- Step 2: Add circular through-hole in top-right corner ---
        result = (
            result
            .faces(">Z").workplane()
            .center(hole_x, hole_y)
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_r**2 * height
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        face_count2 = result.faces().size()
        print(f"\n[Step 2 - Hole] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hole] Expected BB unchanged: x={length:.6f}, y={width:.6f}, z={height:.6f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.8f} (expected ~{expected_vol2:.8f})")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Hole] Total faces: {face_count2} (expected: 8 = 6 box + 2 hole rings - 1 top + 1 top-with-hole)")
        print(f"[Step 2 - Hole] BB X: {'PASS' if abs(bb2.xlen - length) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] BB Y: {'PASS' if abs(bb2.ylen - width)  < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] BB Z: {'PASS' if abs(bb2.zlen - height) < 1e-5 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Vol:  {'PASS' if abs(vol2 - expected_vol2) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Cyl:  {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Debug: Verify hole position ---
        # The hole center should be at (hole_x, hole_y) in XY plane
        # Check that a point at the hole center is NOT inside the solid (it's a void)
        solid = result.val()
        hole_center_mid = (hole_x, hole_y, 0.0)   # midpoint in Z
        is_void = not solid.isInside(hole_center_mid, tolerance=1e-5)
        print(f"\n[Step 2 - Hole position] Hole center at ({hole_x}, {hole_y}, 0.0)")
        print(f"[Step 2 - Hole position] Point at hole center is void (not inside solid): {is_void}")
        print(f"[Step 2 - Hole position] {'PASS' if is_void else 'MISMATCH: hole center should be void'}")
    
        # Check a point well inside the solid body (away from hole)
        body_point = (-0.3, 0.0, 0.0)
        is_solid_there = solid.isInside(body_point, tolerance=1e-5)
        print(f"[Step 2 - Hole position] Body point {body_point} is inside solid: {is_solid_there}")
        print(f"[Step 2 - Hole position] {'PASS' if is_solid_there else 'MISMATCH: body point should be inside solid'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
        hole_vol_f = math.pi * hole_r**2 * height
        expected_vol_f = length * width * height - hole_vol_f
    
        # Bounding box must match original box (hole doesn't change extents)
        assert abs(bb_f.xlen - length) < TOL, \
            f"BB xlen: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width) < TOL, \
            f"BB ylen: expected {width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"BB zlen: expected {height}, got {bb_f.zlen}"
    
        # Volume must be reduced by hole
        assert abs(vol_f - expected_vol_f) / (length * width * height) < 0.01, \
            f"Volume: expected ~{expected_vol_f:.8f}, got {vol_f:.8f}"
    
        # Must have exactly 1 cylindrical face (the hole wall)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Hole center must be void
        solid_f = result.val()
        assert not solid_f.isInside((hole_x, hole_y, 0.0), tolerance=1e-5), \
            f"Hole center ({hole_x}, {hole_y}, 0.0) should be void but is inside solid"
    
        # Body away from hole must be solid
        assert solid_f.isInside((-0.3, 0.0, 0.0), tolerance=1e-5), \
            f"Body point (-0.3, 0.0, 0.0) should be inside solid but is not"
    
        # Hole must be a through-hole: check both top and bottom Z
        assert not solid_f.isInside((hole_x, hole_y,  height * 0.4), tolerance=1e-5), \
            f"Hole should be void near top Z"
        assert not solid_f.isInside((hole_x, hole_y, -height * 0.4), tolerance=1e-5), \
            f"Hole should be void near bottom Z"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672352/gpt_generated.stl')
