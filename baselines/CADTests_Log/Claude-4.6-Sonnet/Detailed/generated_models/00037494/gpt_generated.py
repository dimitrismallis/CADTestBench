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
        outer_size = 0.23077
        inner_size = 0.18462
        pipe_length = 0.75
        wall_thickness = (outer_size - inner_size) / 2  # 0.023075
    
        print(f"[Params] outer_size={outer_size}, inner_size={inner_size}, pipe_length={pipe_length}")
        print(f"[Params] wall_thickness={wall_thickness:.6f}")
        print(f"[Params] outer_half={outer_size/2:.6f}, inner_half={inner_size/2:.6f}")
    
        # --- Step 1: Outer square profile in XZ plane, extruded along Y-axis ---
        # Use "XZ" workplane so the profile is in X-Z and extrusion goes along Y
        outer = (
            cq.Workplane("XZ")
            .rect(outer_size, outer_size)
            .extrude(pipe_length)
        )
    
        # --- Debug: Step 1 ---
        bb = outer.val().BoundingBox()
        vol = outer.val().Volume()
        expected_vol = outer_size * outer_size * pipe_length
        face_count = outer.faces().size()
        print(f"\n[Step 1 - Outer box] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Outer box] Expected: x={outer_size:.5f}, y={pipe_length:.5f}, z={outer_size:.5f}")
        print(f"[Step 1 - Outer box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Outer box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Outer box] xmin={bb.xmin:.5f}, xmax={bb.xmax:.5f}")
        print(f"[Step 1 - Outer box] ymin={bb.ymin:.5f}, ymax={bb.ymax:.5f}")
        print(f"[Step 1 - Outer box] zmin={bb.zmin:.5f}, zmax={bb.zmax:.5f}")
        print(f"[Step 1 - Outer box] X: {'PASS' if abs(bb.xlen - outer_size) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer box] Y: {'PASS' if abs(bb.ylen - pipe_length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer box] Z: {'PASS' if abs(bb.zlen - outer_size) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Outer box] Vol: {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
    
        # --- Step 2: Cut inner square profile (hollow out the pipe) ---
        # Select the +Y face and cut the inner square through the entire solid
        result = (
            outer
            .faces(">Y")
            .workplane()
            .rect(inner_size, inner_size)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        outer_vol = outer_size * outer_size * pipe_length
        inner_vol = inner_size * inner_size * pipe_length
        expected_vol2 = outer_vol - inner_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"\n[Step 2 - Hollow pipe] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Hollow pipe] Expected: x={outer_size:.5f}, y={pipe_length:.5f}, z={outer_size:.5f}")
        print(f"[Step 2 - Hollow pipe] Volume: {vol2:.6f} (expected: {expected_vol2:.6f})")
        print(f"[Step 2 - Hollow pipe] Total faces: {face_count2}")
        print(f"[Step 2 - Hollow pipe] Planar faces: {plane_faces}")
        print(f"[Step 2 - Hollow pipe] Cylindrical faces: {cyl_faces} (expected: 0 for square pipe)")
        print(f"[Step 2 - Hollow pipe] X: {'PASS' if abs(bb2.xlen - outer_size) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow pipe] Y: {'PASS' if abs(bb2.ylen - pipe_length) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow pipe] Z: {'PASS' if abs(bb2.zlen - outer_size) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hollow pipe] Vol: {'PASS' if abs(vol2 - expected_vol2) < 0.0001 else 'MISMATCH'}")
    
        # --- Debug: isInside probing ---
        solid_shape = result.val()
        # Probe several points to understand geometry layout
        bb_f = result.val().BoundingBox()
        cx = (bb_f.xmin + bb_f.xmax) / 2
        cy = (bb_f.ymin + bb_f.ymax) / 2
        cz = (bb_f.zmin + bb_f.zmax) / 2
        print(f"\n[Debug isInside] Bounding box center: ({cx:.5f}, {cy:.5f}, {cz:.5f})")
    
        # Center of pipe bore (should be hollow)
        p_bore = (cx, cy, cz)
        print(f"[Debug isInside] Bore center {p_bore}: isInside={solid_shape.isInside(p_bore)}")
    
        # Point clearly in the wall: midpoint between inner and outer surfaces in X, at pipe mid-Y, Z=center
        outer_half = outer_size / 2
        inner_half = inner_size / 2
        wall_mid_x = (inner_half + outer_half) / 2  # midpoint of wall in X
        p_wall_x = (cx + wall_mid_x, cy, cz)
        print(f"[Debug isInside] Wall point (X-side) {p_wall_x}: isInside={solid_shape.isInside(p_wall_x)}")
    
        # Point in wall on Z side
        p_wall_z = (cx, cy, cz + wall_mid_x)
        print(f"[Debug isInside] Wall point (Z-side) {p_wall_z}: isInside={solid_shape.isInside(p_wall_z)}")
    
        # Point outside the pipe entirely
        p_outside = (cx + outer_half * 2, cy, cz)
        print(f"[Debug isInside] Outside point {p_outside}: isInside={solid_shape.isInside(p_outside)}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_f.xlen - outer_size) < TOL, \
            f"X dimension: expected {outer_size}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - pipe_length) < TOL, \
            f"Y dimension (pipe length): expected {pipe_length}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - outer_size) < TOL, \
            f"Z dimension: expected {outer_size}, got {bb_f.zlen}"
    
        # Volume check: outer box minus inner hole
        outer_vol_f = outer_size * outer_size * pipe_length
        inner_vol_f = inner_size * inner_size * pipe_length
        expected_vol_f = outer_vol_f - inner_vol_f
        assert abs(vol_f - expected_vol_f) < 0.0001, \
            f"Volume: expected {expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # No cylindrical faces (square cross-section pipe)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Should have 10 planar faces: 4 outer walls + 4 inner walls + 2 annular end faces
        total_faces = result.faces().size()
        assert total_faces == 10, \
            f"Total faces: expected 10 (4 outer + 4 inner + 2 ends), got {total_faces}"
    
        # Pipe is hollow: center of bore should NOT be inside solid
        cx = (bb_f.xmin + bb_f.xmax) / 2
        cy = (bb_f.ymin + bb_f.ymax) / 2
        cz = (bb_f.zmin + bb_f.zmax) / 2
        bore_center = (cx, cy, cz)
        assert not solid_shape.isInside(bore_center), \
            f"Pipe bore center {bore_center} should be hollow (not inside solid)"
    
        # Wall material check: midpoint of wall thickness in X direction, at pipe mid-length, Z=center
        # Use absolute coordinates based on bounding box
        outer_half = outer_size / 2
        inner_half = inner_size / 2
        # Wall midpoint in X: from cx+inner_half to cx+outer_half, midpoint = cx + (inner_half+outer_half)/2
        wall_mid_offset = (inner_half + outer_half) / 2
        wall_point_x = (cx + wall_mid_offset, cy, cz)
        assert solid_shape.isInside(wall_point_x), \
            f"Wall point {wall_point_x} should be inside solid (in the wall material)"
    
        # Wall material check on Z side
        wall_point_z = (cx, cy, cz + wall_mid_offset)
        assert solid_shape.isInside(wall_point_z), \
            f"Wall point {wall_point_z} should be inside solid (in the wall material)"
    
        # Point outside the pipe should not be inside
        outside_point = (cx + outer_half * 1.5, cy, cz)
        assert not solid_shape.isInside(outside_point), \
            f"Outside point {outside_point} should not be inside solid"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Rectangular pipe: {outer_size}x{outer_size} outer, {inner_size}x{inner_size} inner, {pipe_length} long")
        print(f"[Final] Wall thickness: {wall_thickness:.6f} on each side")
        print(f"[Final] Volume: {vol_f:.6f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00037494/gpt_generated.stl')
