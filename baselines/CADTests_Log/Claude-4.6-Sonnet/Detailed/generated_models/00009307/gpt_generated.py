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
        table_length = 1.5
        table_width  = 0.32143
        table_height = 0.064286
    
        leg_length = 0.064286
        leg_width  = 0.32143
        leg_height = 0.47129
    
        # Table surface centered at origin:
        #   x in [-0.75, 0.75], y in [-0.160715, 0.160715], z in [-0.032143, 0.032143]
        # Legs: top face flush with table bottom (z = -0.032143)
        #   leg z_center = -table_height/2 - leg_height/2
        # Left leg center x  = -table_length/2 + table_length/3 = -0.25
        # Right leg center x =  table_length/2 - table_length/3 =  0.25
    
        leg_z_center = -table_height / 2 - leg_height / 2
    
        left_leg_x  = -table_length / 2 + table_length / 3   # = -0.25
        right_leg_x =  table_length / 2 - table_length / 3   # =  0.25
    
        # --- Step 1: Create table surface ---
        table_surface = (
            cq.Workplane("XY")
            .box(table_length, table_width, table_height)
        )
    
        # --- Debug: Step 1 ---
        bb = table_surface.val().BoundingBox()
        vol = table_surface.val().Volume()
        expected_vol = table_length * table_width * table_height
        print(f"[Step 1 - Table Surface] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Table Surface] Expected: {table_length:.5f} x {table_width:.5f} x {table_height:.5f}")
        print(f"[Step 1 - Table Surface] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Table Surface] Faces: {table_surface.faces().size()} (expected 6)")
        print(f"[Step 1 - Table Surface] {'PASS' if abs(bb.xlen - table_length) < 0.001 and abs(bb.ylen - table_width) < 0.001 and abs(bb.zlen - table_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create left leg ---
        left_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, True))
            .translate((left_leg_x, 0, leg_z_center))
        )
    
        # --- Debug: Step 2 ---
        bb2 = left_leg.val().BoundingBox()
        vol2 = left_leg.val().Volume()
        expected_leg_vol = leg_length * leg_width * leg_height
        print(f"[Step 2 - Left Leg] BBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Left Leg] Expected: {leg_length:.5f} x {leg_width:.5f} x {leg_height:.5f}")
        print(f"[Step 2 - Left Leg] Volume: {vol2:.6f}, Expected: {expected_leg_vol:.6f}")
        print(f"[Step 2 - Left Leg] Center X: {bb2.xmin + bb2.xlen/2:.5f}, Expected: {left_leg_x:.5f}")
        print(f"[Step 2 - Left Leg] Center Z: {bb2.zmin + bb2.zlen/2:.5f}, Expected: {leg_z_center:.5f}")
        print(f"[Step 2 - Left Leg] Top Z: {bb2.zmax:.5f}, Expected (table bottom): {-table_height/2:.5f}")
        print(f"[Step 2 - Left Leg] {'PASS' if abs(bb2.xlen - leg_length) < 0.001 and abs(bb2.ylen - leg_width) < 0.001 and abs(bb2.zlen - leg_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Create right leg ---
        right_leg = (
            cq.Workplane("XY")
            .box(leg_length, leg_width, leg_height, centered=(True, True, True))
            .translate((right_leg_x, 0, leg_z_center))
        )
    
        # --- Debug: Step 3 ---
        bb3 = right_leg.val().BoundingBox()
        vol3 = right_leg.val().Volume()
        print(f"[Step 3 - Right Leg] BBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Right Leg] Expected: {leg_length:.5f} x {leg_width:.5f} x {leg_height:.5f}")
        print(f"[Step 3 - Right Leg] Volume: {vol3:.6f}, Expected: {expected_leg_vol:.6f}")
        print(f"[Step 3 - Right Leg] Center X: {bb3.xmin + bb3.xlen/2:.5f}, Expected: {right_leg_x:.5f}")
        print(f"[Step 3 - Right Leg] Center Z: {bb3.zmin + bb3.zlen/2:.5f}, Expected: {leg_z_center:.5f}")
        print(f"[Step 3 - Right Leg] Top Z: {bb3.zmax:.5f}, Expected (table bottom): {-table_height/2:.5f}")
        print(f"[Step 3 - Right Leg] {'PASS' if abs(bb3.xlen - leg_length) < 0.001 and abs(bb3.ylen - leg_width) < 0.001 and abs(bb3.zlen - leg_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Union all parts ---
        result = table_surface.union(left_leg).union(right_leg)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_total_vol = expected_vol + 2 * expected_leg_vol
        # Total Z span: from top of table (+table_height/2) to bottom of legs (-(table_height/2 + leg_height))
        # zlen = table_height/2 - (-(table_height/2 + leg_height)) = table_height + leg_height
        expected_zlen = table_height + leg_height
        expected_zmax = table_height / 2
        expected_zmin = -(table_height / 2 + leg_height)
        print(f"[Step 4 - Union] BBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Union] Expected X: {table_length:.5f}, Y: {table_width:.5f}, Z: {expected_zlen:.5f}")
        print(f"[Step 4 - Union] Volume: {vol4:.6f}, Expected: {expected_total_vol:.6f}")
        print(f"[Step 4 - Union] BBox zmax: {bb4.zmax:.5f}, Expected: {expected_zmax:.5f}")
        print(f"[Step 4 - Union] BBox zmin: {bb4.zmin:.5f}, Expected: {expected_zmin:.5f}")
        print(f"[Step 4 - Union] Solids: {result.solids().size()}")
        zlen_ok = abs(bb4.zlen - expected_zlen) < 0.001
        xlen_ok = abs(bb4.xlen - table_length) < 0.001
        ylen_ok = abs(bb4.ylen - table_width) < 0.001
        print(f"[Step 4 - Union] {'PASS' if xlen_ok and ylen_ok and zlen_ok else 'MISMATCH: overall dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb_f = result.val().BoundingBox()
    
        # Overall bounding box X and Y
        assert abs(bb_f.xlen - table_length) < TOL, \
            f"Overall X: expected {table_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - table_width) < TOL, \
            f"Overall Y: expected {table_width}, got {bb_f.ylen}"
    
        # Total Z span = table_height + leg_height
        # (from +table_height/2 at top to -(table_height/2 + leg_height) at bottom)
        expected_zlen = table_height + leg_height
        assert abs(bb_f.zlen - expected_zlen) < TOL, \
            f"Overall Z: expected {expected_zlen:.5f}, got {bb_f.zlen:.5f}"
    
        # Top of table at z = +table_height/2
        assert abs(bb_f.zmax - table_height / 2) < TOL, \
            f"Table top Z: expected {table_height/2:.5f}, got {bb_f.zmax:.5f}"
    
        # Bottom of legs at z = -(table_height/2 + leg_height)
        expected_zmin = -(table_height / 2 + leg_height)
        assert abs(bb_f.zmin - expected_zmin) < TOL, \
            f"Leg bottom Z: expected {expected_zmin:.5f}, got {bb_f.zmin:.5f}"
    
        # X extents match table length
        assert abs(bb_f.xmin - (-table_length / 2)) < TOL, \
            f"X min: expected {-table_length/2:.5f}, got {bb_f.xmin:.5f}"
        assert abs(bb_f.xmax - (table_length / 2)) < TOL, \
            f"X max: expected {table_length/2:.5f}, got {bb_f.xmax:.5f}"
    
        # Volume: table surface + 2 legs (no overlap — legs are below table)
        vol_f = result.val().Volume()
        expected_vol_total = table_length * table_width * table_height + 2 * leg_length * leg_width * leg_height
        assert abs(vol_f - expected_vol_total) / expected_vol_total < 0.01, \
            f"Volume: expected ~{expected_vol_total:.6f}, got {vol_f:.6f}"
    
        # Single unified solid
        assert result.solids().size() == 1, \
            f"Expected 1 solid after union, got {result.solids().size()}"
    
        # isInside checks for key points
        solid = result.val()
    
        # Point inside left leg (below table surface)
        left_leg_test_pt = (left_leg_x, 0, leg_z_center)
        assert solid.isInside(left_leg_test_pt), \
            f"Left leg center point {left_leg_test_pt} should be inside solid"
    
        # Point inside right leg (below table surface)
        right_leg_test_pt = (right_leg_x, 0, leg_z_center)
        assert solid.isInside(right_leg_test_pt), \
            f"Right leg center point {right_leg_test_pt} should be inside solid"
    
        # Point inside table surface
        table_test_pt = (0, 0, 0)
        assert solid.isInside(table_test_pt), \
            f"Table center point {table_test_pt} should be inside solid"
    
        # Point between legs below table — should NOT be inside
        gap_pt = (0, 0, leg_z_center)
        assert not solid.isInside(gap_pt), \
            f"Gap point {gap_pt} between legs should NOT be inside solid"
    
        print("[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009307/gpt_generated.stl')
