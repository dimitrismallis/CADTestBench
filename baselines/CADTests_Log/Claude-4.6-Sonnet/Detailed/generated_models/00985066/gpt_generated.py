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
        # Horizontal section
        horiz_length = 1.175   # x
        horiz_width  = 0.35    # y
        horiz_height = 0.025   # z
    
        # Columns (upright)
        col_length = 0.05      # x
        col_width  = 0.35      # y
        col_height = 0.725     # z
    
        # --- Step 1: Horizontal base section ---
        # Centered at origin: x in [-0.5875, 0.5875], y in [-0.175, 0.175], z in [-0.0125, 0.0125]
        horiz = cq.Workplane("XY").box(horiz_length, horiz_width, horiz_height)
    
        # --- Debug: Step 1 ---
        bb1 = horiz.val().BoundingBox()
        print(f"[Step 1 - Horizontal section] BBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Horizontal section] Expected: x=1.175, y=0.35, z=0.025")
        vol1 = horiz.val().Volume()
        exp_vol1 = horiz_length * horiz_width * horiz_height
        print(f"[Step 1 - Horizontal section] Volume: {vol1:.6f}, Expected: {exp_vol1:.6f}")
        print(f"[Step 1 - Horizontal section] {'PASS' if abs(bb1.xlen - horiz_length) < 0.001 and abs(bb1.ylen - horiz_width) < 0.001 and abs(bb1.zlen - horiz_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Left column ---
        # Left column x-center: -horiz_length/2 + col_length/2 = -0.5875 + 0.025 = -0.5625
        # z-center: horiz_height/2 + col_height/2 = 0.0125 + 0.3625 = 0.375
        left_col_x = -horiz_length / 2 + col_length / 2
        col_z_center = horiz_height / 2 + col_height / 2
    
        left_col = cq.Workplane("XY").box(
            col_length, col_width, col_height,
            centered=True
        ).translate((left_col_x, 0, col_z_center))
    
        # --- Debug: Step 2 ---
        bb2 = left_col.val().BoundingBox()
        print(f"[Step 2 - Left column] BBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Left column] Expected: x=0.05, y=0.35, z=0.725")
        print(f"[Step 2 - Left column] Center: x={bb2.xmin + bb2.xlen/2:.4f}, z={bb2.zmin + bb2.zlen/2:.4f}")
        print(f"[Step 2 - Left column] Expected center: x={left_col_x:.4f}, z={col_z_center:.4f}")
        print(f"[Step 2 - Left column] {'PASS' if abs(bb2.xlen - col_length) < 0.001 and abs(bb2.ylen - col_width) < 0.001 and abs(bb2.zlen - col_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Right column ---
        right_col_x = horiz_length / 2 - col_length / 2
    
        right_col = cq.Workplane("XY").box(
            col_length, col_width, col_height,
            centered=True
        ).translate((right_col_x, 0, col_z_center))
    
        # --- Debug: Step 3 ---
        bb3 = right_col.val().BoundingBox()
        print(f"[Step 3 - Right column] BBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Right column] Expected: x=0.05, y=0.35, z=0.725")
        print(f"[Step 3 - Right column] Center: x={bb3.xmin + bb3.xlen/2:.4f}, z={bb3.zmin + bb3.zlen/2:.4f}")
        print(f"[Step 3 - Right column] Expected center: x={right_col_x:.4f}, z={col_z_center:.4f}")
        print(f"[Step 3 - Right column] {'PASS' if abs(bb3.xlen - col_length) < 0.001 and abs(bb3.ylen - col_width) < 0.001 and abs(bb3.zlen - col_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Union all three parts ---
        result = horiz.union(left_col).union(right_col)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        print(f"[Step 4 - Union] BBox: x={bb4.xlen:.4f}, y={bb4.ylen:.4f}, z={bb4.zlen:.4f}")
        # Overall x should be 1.175 (horiz dominates), y=0.35, z = horiz_height + col_height = 0.025 + 0.725 = 0.75
        expected_total_z = horiz_height + col_height
        print(f"[Step 4 - Union] Expected: x=1.175, y=0.35, z={expected_total_z:.4f}")
        vol4 = result.val().Volume()
        # Volume = horiz + 2*col (columns sit on top, no overlap since they're at the ends)
        exp_vol4 = (horiz_length * horiz_width * horiz_height) + 2 * (col_length * col_width * col_height)
        print(f"[Step 4 - Union] Volume: {vol4:.6f}, Expected: {exp_vol4:.6f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.xlen - horiz_length) < 0.001 and abs(bb4.ylen - horiz_width) < 0.001 and abs(bb4.zlen - expected_total_z) < 0.001 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 4 - Union] Volume {'PASS' if abs(vol4 - exp_vol4) / exp_vol4 < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - horiz_length) < TOL, \
            f"Overall X: expected {horiz_length}, got {bb.xlen}"
        assert abs(bb.ylen - horiz_width) < TOL, \
            f"Overall Y: expected {horiz_width}, got {bb.ylen}"
        total_z = horiz_height + col_height
        assert abs(bb.zlen - total_z) < TOL, \
            f"Overall Z: expected {total_z}, got {bb.zlen}"
    
        # Z extents: bottom of horiz at -horiz_height/2, top of columns at horiz_height/2 + col_height
        assert abs(bb.zmin - (-horiz_height / 2)) < TOL, \
            f"Z min: expected {-horiz_height/2}, got {bb.zmin}"
        assert abs(bb.zmax - (horiz_height / 2 + col_height)) < TOL, \
            f"Z max: expected {horiz_height/2 + col_height}, got {bb.zmax}"
    
        # Volume check: horiz + 2 columns (no overlap at ends)
        expected_vol = (horiz_length * horiz_width * horiz_height) + \
                       2 * (col_length * col_width * col_height)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Columns should be at the ends: check x extents
        assert abs(bb.xmin - (-horiz_length / 2)) < TOL, \
            f"X min: expected {-horiz_length/2}, got {bb.xmin}"
        assert abs(bb.xmax - (horiz_length / 2)) < TOL, \
            f"X max: expected {horiz_length/2}, got {bb.xmax}"
    
        # Check that the interior of the U-shape is hollow (point between columns, above horiz)
        # A point at x=0, y=0, z=0.4 should be OUTSIDE the solid (in the gap between columns)
        mid_point = (0, 0, 0.4)
        solid_shape = result.val()
        is_inside_mid = solid_shape.isInside(mid_point)
        assert not is_inside_mid, \
            f"Point {mid_point} should be outside (in U-gap), but isInside returned True"
    
        # A point inside the left column should be inside
        left_col_point = (left_col_x, 0, col_z_center)
        is_inside_left = solid_shape.isInside(left_col_point)
        assert is_inside_left, \
            f"Point {left_col_point} should be inside left column, but isInside returned False"
    
        # A point inside the right column should be inside
        right_col_point = (right_col_x, 0, col_z_center)
        is_inside_right = solid_shape.isInside(right_col_point)
        assert is_inside_right, \
            f"Point {right_col_point} should be inside right column, but isInside returned False"
    
        # A point inside the horizontal section should be inside
        horiz_point = (0, 0, 0)
        is_inside_horiz = solid_shape.isInside(horiz_point)
        assert is_inside_horiz, \
            f"Point {horiz_point} should be inside horizontal section, but isInside returned False"
    
        # Planar faces only (no cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, \
            f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00985066/gpt_generated.stl')
