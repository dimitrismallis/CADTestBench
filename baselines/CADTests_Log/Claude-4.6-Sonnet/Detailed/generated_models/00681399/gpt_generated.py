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
        block_length = 0.990099
        block_width  = 0.415842
        block_height = 0.990099
    
        hole_diameter    = 0.471867
        hole_radius      = hole_diameter / 2.0   # 0.235934
    
        pipe_outer_diam  = 0.517113
        pipe_outer_rad   = pipe_outer_diam / 2.0  # 0.258557
        pipe_inner_diam  = hole_diameter           # 0.471867
        pipe_inner_rad   = hole_radius             # 0.235934
        pipe_height      = 0.334158
    
        translate_vec    = (0, -0.207921, 0.025308)
    
        # Note: hole_radius (0.235934) > block_width/2 (0.207921)
        # So the hole breaks through the Y sides of the block — expected geometry
        # Note: pipe_outer_rad (0.258557) > block_width/2 (0.207921)
        # So the pipe extends beyond the block in Y — Y bounding box = pipe_outer_diam
    
        # --- Step 1: Create the square block ---
        block = cq.Workplane("XY").box(block_length, block_width, block_height)
    
        # --- Debug: Step 1 ---
        bb1 = block.val().BoundingBox()
        vol1 = block.val().Volume()
        expected_vol1 = block_length * block_width * block_height
        print(f"[Step 1 - Block] BBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Block] Expected: {block_length:.6f} x {block_width:.6f} x {block_height:.6f}")
        print(f"[Step 1 - Block] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Block] Faces: {block.faces().size()} (expected 6)")
        print(f"[Step 1 - Block] {'PASS' if abs(bb1.xlen - block_length) < 0.001 and abs(bb1.ylen - block_width) < 0.001 and abs(bb1.zlen - block_height) < 0.001 else 'MISMATCH: block dimensions wrong'}")
    
        # --- Step 2: Cut circular hole through the block from the top ---
        # hole_radius (0.235934) > block_width/2 (0.207921), so hole breaks through Y sides
        block_with_hole = (
            block
            .faces(">Z").workplane()
            .circle(hole_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = block_with_hole.val().BoundingBox()
        vol2 = block_with_hole.val().Volume()
        cyl_faces2 = block_with_hole.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.6f}")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces2} (hole breaks through Y sides -> 2 expected)")
        print(f"[Step 2 - Hole] Volume < block volume: {'PASS' if vol2 < vol1 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] {'PASS' if cyl_faces2 >= 1 else 'MISMATCH: no cylindrical faces found'}")
    
        # --- Step 3a: Add outer cylinder of pipe on top of block ---
        # pipe_outer_rad (0.258557) > block_width/2 (0.207921), pipe extends beyond block in Y
        pipe_outer = (
            block_with_hole
            .faces(">Z").workplane()
            .circle(pipe_outer_rad)
            .extrude(pipe_height)
        )
    
        # --- Debug: Step 3a - outer cylinder added ---
        bb3a = pipe_outer.val().BoundingBox()
        vol3a = pipe_outer.val().Volume()
        expected_zlen = block_height + pipe_height  # 1.324257
        print(f"[Step 3a - Outer pipe] BBox: x={bb3a.xlen:.6f}, y={bb3a.ylen:.6f}, z={bb3a.zlen:.6f}")
        print(f"[Step 3a - Outer pipe] Volume: {vol3a:.6f}")
        print(f"[Step 3a - Outer pipe] Expected zlen ~{expected_zlen:.6f}")
        print(f"[Step 3a - Outer pipe] Expected ylen ~{pipe_outer_diam:.6f} (pipe wider than block)")
        print(f"[Step 3a - Outer pipe] zlen match: {'PASS' if abs(bb3a.zlen - expected_zlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3a - Outer pipe] ylen match: {'PASS' if abs(bb3a.ylen - pipe_outer_diam) < 0.01 else 'MISMATCH'}")
    
        # --- Step 3b: Cut inner hole through the pipe (hollow pipe) ---
        assembly = (
            pipe_outer
            .faces(">Z").workplane()
            .circle(pipe_inner_rad)
            .cutThruAll()
        )
    
        # --- Debug: Step 3b - inner hole cut through pipe ---
        bb3b = assembly.val().BoundingBox()
        vol3b = assembly.val().Volume()
        cyl_faces3b = assembly.faces("%Cylinder").size()
        print(f"[Step 3b - Hollow pipe] BBox: x={bb3b.xlen:.6f}, y={bb3b.ylen:.6f}, z={bb3b.zlen:.6f}")
        print(f"[Step 3b - Hollow pipe] Volume: {vol3b:.6f}")
        print(f"[Step 3b - Hollow pipe] Cylindrical faces: {cyl_faces3b}")
        print(f"[Step 3b - Hollow pipe] Volume < outer pipe volume: {'PASS' if vol3b < vol3a else 'MISMATCH'}")
    
        # --- Step 4: Translate the entire assembly ---
        tx, ty, tz = translate_vec
        result = assembly.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        x_center = 0.5 * (bb4.xmin + bb4.xmax)
        y_center = 0.5 * (bb4.ymin + bb4.ymax)
        print(f"[Step 4 - Translated] BBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Translated] BBox center: x={x_center:.6f}, y={y_center:.6f}")
        print(f"[Step 4 - Translated] Volume: {vol4:.6f} (should match step 3b: {vol3b:.6f})")
        print(f"[Step 4 - Translated] Volume match: {'PASS' if abs(vol4 - vol3b) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - Translated] X center match (expected {tx}): {'PASS' if abs(x_center - tx) < 0.005 else 'MISMATCH'}")
        print(f"[Step 4 - Translated] Y center match (expected {ty}): {'PASS' if abs(y_center - ty) < 0.005 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.005
    
        # X extent: block_length dominates (pipe_outer_rad=0.258557 < block_length/2=0.495050)
        assert abs(bb4.xlen - block_length) < TOL, \
            f"X extent: expected {block_length:.6f}, got {bb4.xlen:.6f}"
    
        # Y extent: pipe_outer_diam (0.517113) since pipe is wider than block in Y
        assert abs(bb4.ylen - pipe_outer_diam) < TOL, \
            f"Y extent: expected {pipe_outer_diam:.6f} (pipe outer diam), got {bb4.ylen:.6f}"
    
        # Z extent: block_height + pipe_height
        expected_total_z = block_height + pipe_height
        assert abs(bb4.zlen - expected_total_z) < TOL, \
            f"Z extent: expected {expected_total_z:.6f}, got {bb4.zlen:.6f}"
    
        # Volume should be preserved through translation
        assert abs(vol4 - vol3b) < 0.001, \
            f"Volume changed during translation: before={vol3b:.6f}, after={vol4:.6f}"
    
        # Volume should be less than block volume (material was removed)
        assert vol4 < expected_vol1, \
            f"Volume should be less than solid block: block={expected_vol1:.6f}, got={vol4:.6f}"
    
        # Cylindrical faces: at least 2
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count >= 2, \
            f"Cylindrical faces: expected >= 2, got {cyl_count}"
    
        # Translation check: x-center should be at tx=0, y-center at ty=-0.207921
        assert abs(x_center - tx) < TOL, \
            f"X center after translation: expected {tx:.6f}, got {x_center:.6f}"
        assert abs(y_center - ty) < TOL, \
            f"Y center after translation: expected {ty:.6f}, got {y_center:.6f}"
    
        # --- Hollow bore check ---
        # The pipe bore center axis is at (tx, ty) = (0, -0.207921)
        # The pipe section spans from z = bb4.zmax - pipe_height to z = bb4.zmax
        pipe_top_z    = bb4.zmax
        pipe_bottom_z = pipe_top_z - pipe_height
        pipe_mid_z    = (pipe_top_z + pipe_bottom_z) / 2.0
    
        # Point at the center of the bore (radius=0) — should be OUTSIDE (hollow)
        bore_center_point = (tx, ty, pipe_mid_z)
        solid_shape = result.val()
        is_inside_bore = solid_shape.isInside(bore_center_point)
        print(f"[Final] Point at bore center {bore_center_point} isInside: {is_inside_bore} (expected False - hollow)")
        assert not is_inside_bore, \
            f"Point at bore center should be outside solid (hollow), but isInside returned True"
    
        # Point in the pipe wall: radial distance = midpoint between inner and outer radius
        # from the pipe center axis (tx, ty)
        wall_mid_rad = (pipe_inner_rad + pipe_outer_rad) / 2.0  # 0.247246
        # Offset in +X direction (pipe is centered, X has plenty of room)
        wall_test_x = tx + wall_mid_rad
        wall_test_y = ty
        wall_test_z = pipe_mid_z
        wall_test_point = (wall_test_x, wall_test_y, wall_test_z)
        is_inside_wall = solid_shape.isInside(wall_test_point)
        print(f"[Final] Point in pipe wall {wall_test_point} isInside: {is_inside_wall} (expected True - solid wall)")
        print(f"[Final] wall_mid_rad={wall_mid_rad:.6f}, pipe_inner_rad={pipe_inner_rad:.6f}, pipe_outer_rad={pipe_outer_rad:.6f}")
        assert is_inside_wall, \
            f"Point in pipe wall should be inside solid, but isInside returned False"
    
        # Point clearly outside the assembly — should be OUTSIDE
        outside_point = (tx + block_length, ty, pipe_mid_z)
        is_inside_outside = solid_shape.isInside(outside_point)
        print(f"[Final] Point outside assembly {outside_point} isInside: {is_inside_outside} (expected False)")
        assert not is_inside_outside, \
            f"Point outside assembly should not be inside solid"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Total volume: {vol4:.6f}")
        print(f"[Final] Bounding box: {bb4.xlen:.6f} x {bb4.ylen:.6f} x {bb4.zlen:.6f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681399/gpt_generated.stl')
