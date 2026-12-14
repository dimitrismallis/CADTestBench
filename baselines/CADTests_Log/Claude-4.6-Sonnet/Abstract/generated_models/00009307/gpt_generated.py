import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        table_length = 120.0   # X direction
        table_width  = 60.0    # Y direction
        table_thick  = 10.0    # Z direction (tabletop thickness)
    
        leg_height   = table_length / 3.0   # = 40 mm
        leg_thick    = 10.0                  # leg thickness in X direction
        leg_depth    = table_width           # leg depth in Y = same as table width = 60 mm
    
        # Tabletop: centered at origin, spans X: -60..+60, Y: -30..+30, Z: 0..+10
        # We'll place tabletop with centered=(True, True, False) so bottom is at Z=0
        # Legs hang below: Z: -40..0
    
        # --- Step 1: Create the tabletop ---
        tabletop = (
            cq.Workplane("XY")
            .box(table_length, table_width, table_thick,
                 centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = tabletop.val().BoundingBox()
        vol = tabletop.val().Volume()
        expected_vol = table_length * table_width * table_thick
        print(f"[Step 1 - Tabletop] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Tabletop] Expected:    x={table_length:.2f}, y={table_width:.2f}, z={table_thick:.2f}")
        print(f"[Step 1 - Tabletop] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Tabletop] Faces: {tabletop.faces().size()} (expected: 6)")
        print(f"[Step 1 - Tabletop] Z range: {bb.zmin:.2f} to {bb.zmax:.2f} (expected: 0 to {table_thick:.2f})")
        print(f"[Step 1 - Tabletop] {'PASS' if abs(bb.xlen - table_length) < 0.01 and abs(bb.ylen - table_width) < 0.01 and abs(bb.zlen - table_thick) < 0.01 else 'MISMATCH: tabletop dimensions wrong'}")
    
        # --- Step 2: Create the left leg ---
        # Left leg: positioned at left edge of table (x = -table_length/2)
        # Leg spans X: -table_length/2 .. -table_length/2 + leg_thick
        # Leg spans Y: -table_width/2 .. +table_width/2 (same as table)
        # Leg spans Z: -leg_height .. 0 (hanging below tabletop)
        left_leg_x_center = -table_length / 2.0 + leg_thick / 2.0
        left_leg_z_center = -leg_height / 2.0
    
        left_leg = (
            cq.Workplane("XY")
            .center(left_leg_x_center, 0)
            .box(leg_thick, leg_depth, leg_height,
                 centered=(True, True, True))
            .translate((0, 0, left_leg_z_center))
        )
    
        # --- Debug: Step 2 ---
        bb2 = left_leg.val().BoundingBox()
        vol2 = left_leg.val().Volume()
        expected_vol2 = leg_thick * leg_depth * leg_height
        print(f"\n[Step 2 - Left Leg] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Left Leg] Expected:    x={leg_thick:.2f}, y={leg_depth:.2f}, z={leg_height:.2f}")
        print(f"[Step 2 - Left Leg] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Left Leg] X range: {bb2.xmin:.2f} to {bb2.xmax:.2f} (expected: {-table_length/2:.2f} to {-table_length/2+leg_thick:.2f})")
        print(f"[Step 2 - Left Leg] Z range: {bb2.zmin:.2f} to {bb2.zmax:.2f} (expected: {-leg_height:.2f} to 0.00)")
        print(f"[Step 2 - Left Leg] {'PASS' if abs(bb2.xlen - leg_thick) < 0.01 and abs(bb2.ylen - leg_depth) < 0.01 and abs(bb2.zlen - leg_height) < 0.01 else 'MISMATCH: left leg dimensions wrong'}")
    
        # --- Step 3: Create the right leg ---
        right_leg_x_center = table_length / 2.0 - leg_thick / 2.0
        right_leg_z_center = -leg_height / 2.0
    
        right_leg = (
            cq.Workplane("XY")
            .center(right_leg_x_center, 0)
            .box(leg_thick, leg_depth, leg_height,
                 centered=(True, True, True))
            .translate((0, 0, right_leg_z_center))
        )
    
        # --- Debug: Step 3 ---
        bb3 = right_leg.val().BoundingBox()
        vol3 = right_leg.val().Volume()
        expected_vol3 = leg_thick * leg_depth * leg_height
        print(f"\n[Step 3 - Right Leg] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Right Leg] Expected:    x={leg_thick:.2f}, y={leg_depth:.2f}, z={leg_height:.2f}")
        print(f"[Step 3 - Right Leg] Volume: {vol3:.2f} (expected: {expected_vol3:.2f})")
        print(f"[Step 3 - Right Leg] X range: {bb3.xmin:.2f} to {bb3.xmax:.2f} (expected: {table_length/2-leg_thick:.2f} to {table_length/2:.2f})")
        print(f"[Step 3 - Right Leg] Z range: {bb3.zmin:.2f} to {bb3.zmax:.2f} (expected: {-leg_height:.2f} to 0.00)")
        print(f"[Step 3 - Right Leg] {'PASS' if abs(bb3.xlen - leg_thick) < 0.01 and abs(bb3.ylen - leg_depth) < 0.01 and abs(bb3.zlen - leg_height) < 0.01 else 'MISMATCH: right leg dimensions wrong'}")
    
        # --- Step 4: Union all parts into one solid ---
        result = tabletop.union(left_leg).union(right_leg)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        expected_vol4 = (table_length * table_width * table_thick) + 2 * (leg_thick * leg_depth * leg_height)
        print(f"\n[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Expected BB: x={table_length:.2f}, y={table_width:.2f}, z={table_thick + leg_height:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f} (expected: {expected_vol4:.2f})")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Solids: {result.solids().size()}")
        print(f"[Step 4 - Union] Z range: {bb4.zmin:.2f} to {bb4.zmax:.2f} (expected: {-leg_height:.2f} to {table_thick:.2f})")
        print(f"[Step 4 - Union] X range: {bb4.xmin:.2f} to {bb4.xmax:.2f} (expected: {-table_length/2:.2f} to {table_length/2:.2f})")
        bb_x_ok = abs(bb4.xlen - table_length) < 0.01
        bb_y_ok = abs(bb4.ylen - table_width) < 0.01
        bb_z_ok = abs(bb4.zlen - (table_thick + leg_height)) < 0.01
        print(f"[Step 4 - Union] {'PASS' if bb_x_ok and bb_y_ok and bb_z_ok else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        final_bb = result.val().BoundingBox()
        assert abs(final_bb.xlen - table_length) < TOL, \
            f"Overall X: expected {table_length}, got {final_bb.xlen}"
        assert abs(final_bb.ylen - table_width) < TOL, \
            f"Overall Y: expected {table_width}, got {final_bb.ylen}"
        assert abs(final_bb.zlen - (table_thick + leg_height)) < TOL, \
            f"Overall Z: expected {table_thick + leg_height}, got {final_bb.zlen}"
    
        # Z extents: legs go down, tabletop goes up
        assert abs(final_bb.zmin - (-leg_height)) < TOL, \
            f"Z min: expected {-leg_height}, got {final_bb.zmin}"
        assert abs(final_bb.zmax - table_thick) < TOL, \
            f"Z max: expected {table_thick}, got {final_bb.zmax}"
    
        # X extents: table spans full length
        assert abs(final_bb.xmin - (-table_length / 2)) < TOL, \
            f"X min: expected {-table_length/2}, got {final_bb.xmin}"
        assert abs(final_bb.xmax - (table_length / 2)) < TOL, \
            f"X max: expected {table_length/2}, got {final_bb.xmax}"
    
        # Volume: tabletop + 2 legs (no overlap since legs are below tabletop)
        final_vol = result.val().Volume()
        expected_total_vol = (table_length * table_width * table_thick) + \
                              2 * (leg_thick * leg_depth * leg_height)
        assert abs(final_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.1f}, got {final_vol:.1f}"
    
        # Single solid after union
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Leg height is 1/3 of table length
        assert abs(leg_height - table_length / 3.0) < TOL, \
            f"Leg height: expected {table_length/3:.2f} (1/3 of table length), got {leg_height:.2f}"
    
        # Leg depth equals table width
        assert abs(leg_depth - table_width) < TOL, \
            f"Leg depth: expected {table_width} (same as table width), got {leg_depth}"
    
        # Symmetry: center of mass should be at x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X: expected 0 (symmetric), got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y: expected 0 (symmetric), got {com.y:.4f}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Desk: tabletop {table_length}x{table_width}x{table_thick}, "
              f"legs {leg_thick}x{leg_depth}x{leg_height} each")
        print(f"[Final] Total volume: {final_vol:.2f} mm³")
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009307/gpt_generated.stl')
