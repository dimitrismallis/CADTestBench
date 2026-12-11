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
        body_len   = 1.05974    # X
        body_wid   = 0.362338   # Y
        body_dep   = 0.362338   # Z (height of upper body)
    
        cut_len    = 0.954546   # X
        cut_wid    = 0.261039   # Y
        cut_dep    = 0.314632   # Z (depth of hollow cut from top)
    
        leg_len    = 0.041039   # X
        leg_wid    = 0.136796   # Y
        leg_hgt    = 0.314632   # Z
    
        rod_dia    = 0.108522
        rod_rad    = rod_dia / 2.0
    
        # --- Step 1: Upper body box ---
        # Box centered at origin: X in [-body_len/2, body_len/2],
        # Y in [-body_wid/2, body_wid/2], Z in [-body_dep/2, body_dep/2]
        result = cq.Workplane("XY").box(body_len, body_wid, body_dep)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = body_len * body_wid * body_dep
        print(f"[Step 1 - Upper body] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Upper body] Expected: {body_len:.5f} x {body_wid:.5f} x {body_dep:.5f}")
        print(f"[Step 1 - Upper body] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Upper body] {'PASS' if abs(bb.xlen - body_len) < 0.001 and abs(bb.ylen - body_wid) < 0.001 and abs(bb.zlen - body_dep) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Hollow cut from top ---
        # Cut a box of cut_len x cut_wid x cut_dep from the top face center
        # The cut goes from the top face downward by cut_dep
        # Top face is at Z = body_dep/2
        # Cut box center Z = body_dep/2 - cut_dep/2
        cut_z_center = body_dep/2 - cut_dep/2
        cut_box = cq.Workplane("XY").workplane(offset=cut_z_center).box(cut_len, cut_wid, cut_dep)
        result = result.cut(cut_box)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        solid_vol = body_len * body_wid * body_dep
        cut_vol   = cut_len * cut_wid * cut_dep
        expected_vol = solid_vol - cut_vol
        print(f"[Step 2 - Hollow cut] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Hollow cut] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 2 - Hollow cut] Faces: {result.faces().size()}")
        print(f"[Step 2 - Hollow cut] {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Left leg ---
        # Legs hang below the upper body.
        # Upper body bottom face is at Z = -body_dep/2
        # Leg spans Z from -body_dep/2 - leg_hgt to -body_dep/2
        # Leg center Z = -body_dep/2 - leg_hgt/2
        leg_z_center = -body_dep/2 - leg_hgt/2
    
        # Left leg: centered at X = -(body_len/2 - leg_len/2), Y = 0
        left_leg_x = -(body_len/2 - leg_len/2)
        left_leg = cq.Workplane("XY").workplane(offset=leg_z_center).box(leg_len, leg_wid, leg_hgt)
        left_leg = left_leg.translate((left_leg_x, 0, 0))
        result = result.union(left_leg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 3 - Left leg] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 3 - Left leg] Volume: {vol:.6f}")
        print(f"[Step 3 - Left leg] Z min expected: {-body_dep/2 - leg_hgt:.5f}, got: {bb.zmin:.5f}")
        print(f"[Step 3 - Left leg] {'PASS' if abs(bb.zmin - (-body_dep/2 - leg_hgt)) < 0.001 else 'MISMATCH: Z min wrong'}")
    
        # --- Step 4: Right leg ---
        right_leg_x = (body_len/2 - leg_len/2)
        right_leg = cq.Workplane("XY").workplane(offset=leg_z_center).box(leg_len, leg_wid, leg_hgt)
        right_leg = right_leg.translate((right_leg_x, 0, 0))
        result = result.union(right_leg)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 4 - Right leg] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 4 - Right leg] Volume: {vol:.6f}")
        print(f"[Step 4 - Right leg] X span expected: {body_len:.5f}, got: {bb.xlen:.5f}")
        print(f"[Step 4 - Right leg] {'PASS' if abs(bb.xlen - body_len) < 0.001 else 'MISMATCH: X span wrong'}")
    
        # --- Step 5: Connecting rod ---
        # Rod connects inner faces of left and right legs
        # Inner face of left leg at X = left_leg_x + leg_len/2
        # Inner face of right leg at X = right_leg_x - leg_len/2
        rod_x_left  = left_leg_x + leg_len/2
        rod_x_right = right_leg_x - leg_len/2
        rod_length  = rod_x_right - rod_x_left
        rod_x_center = (rod_x_left + rod_x_right) / 2
    
        # Rod positioned near bottom of legs
        # Bottom of legs at Z = -body_dep/2 - leg_hgt
        # Rod center Z slightly above bottom: Z = -body_dep/2 - leg_hgt + rod_rad
        rod_z_center = -body_dep/2 - leg_hgt + rod_rad
    
        print(f"[Step 5 - Rod] rod_length={rod_length:.5f}, rod_x_center={rod_x_center:.5f}, rod_z_center={rod_z_center:.5f}")
    
        # Create cylinder along X axis
        # CadQuery cylinder is along Z by default, so we create it and rotate
        rod = (
            cq.Workplane("YZ")
            .workplane(offset=rod_x_left)
            .circle(rod_rad)
            .extrude(rod_length)
        )
        # Translate rod to correct Z position (currently centered at Z=0)
        rod = rod.translate((0, 0, rod_z_center))
        result = result.union(rod)
    
        # --- Debug: Step 5 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 5 - Rod] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 5 - Rod] Volume: {vol:.6f}")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 5 - Rod] Cylindrical faces: {cyl_faces} (expected >= 1)")
        print(f"[Step 5 - Rod] {'PASS' if cyl_faces >= 1 else 'MISMATCH: no cylindrical faces'}")
    
        # --- Final object verification ---
        TOL = 0.005
    
        bb = result.val().BoundingBox()
        # Overall X should equal body_len
        assert abs(bb.xlen - body_len) < TOL, f"Overall X: expected {body_len}, got {bb.xlen}"
        # Overall Y should equal body_wid (legs are narrower, rod is narrower)
        assert abs(bb.ylen - body_wid) < TOL, f"Overall Y: expected {body_wid}, got {bb.ylen}"
        # Overall Z: body_dep + leg_hgt
        expected_z = body_dep + leg_hgt
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        # Volume: upper body - hollow + 2 legs + rod
        upper_vol = body_len * body_wid * body_dep - cut_len * cut_wid * cut_dep
        legs_vol  = 2 * leg_len * leg_wid * leg_hgt
        rod_vol   = math.pi * rod_rad**2 * rod_length
        expected_total_vol = upper_vol + legs_vol + rod_vol
        actual_vol = result.val().Volume()
        print(f"[Final] Expected volume: {expected_total_vol:.6f}, Actual: {actual_vol:.6f}")
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.4f}, got {actual_vol:.4f}"
    
        # Cylindrical faces (rod)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 1, f"Expected at least 1 cylindrical face, got {cyl_count}"
    
        # Z extents
        assert abs(bb.zmin - (-body_dep/2 - leg_hgt)) < TOL, \
            f"Z min: expected {-body_dep/2 - leg_hgt:.5f}, got {bb.zmin:.5f}"
        assert abs(bb.zmax - body_dep/2) < TOL, \
            f"Z max: expected {body_dep/2:.5f}, got {bb.zmax:.5f}"
    
        # Check hollow: a point inside the hollow should NOT be inside the solid
        hollow_test_point = (0, 0, body_dep/2 - cut_dep/2)
        is_inside = result.val().isInside(hollow_test_point)
        print(f"[Final] Point inside hollow {hollow_test_point}: isInside={is_inside} (expected False)")
        assert not is_inside, f"Hollow not cut: point {hollow_test_point} is inside solid"
    
        # Check a point in the upper body wall IS inside
        wall_test_point = (body_len/2 - 0.01, 0, 0)
        is_wall_inside = result.val().isInside(wall_test_point)
        print(f"[Final] Point in wall {wall_test_point}: isInside={is_wall_inside} (expected True)")
        assert is_wall_inside, f"Wall point {wall_test_point} not inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00851553/gpt_generated.stl')
