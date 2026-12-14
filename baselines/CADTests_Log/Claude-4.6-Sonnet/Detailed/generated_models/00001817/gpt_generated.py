import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        top_length = 1.20302
        top_width  = 0.55872
        top_height = 0.020134
    
        leg_side   = 0.060403
        leg_height = 0.75
    
        # Table top is centered at origin: z from -top_height/2 to +top_height/2
        top_z_bottom = -top_height / 2.0
    
        # Leg center positions in X,Y (inset from corners by half leg side)
        leg_x_offset = top_length / 2.0 - leg_side / 2.0
        leg_y_offset = top_width  / 2.0 - leg_side / 2.0
    
        # Leg center Z: top of leg at top_z_bottom, so center at top_z_bottom - leg_height/2
        leg_z_center = top_z_bottom - leg_height / 2.0
    
        # --- Step 1: Create table top ---
        table_top = cq.Workplane("XY").box(top_length, top_width, top_height)
    
        # --- Debug: Step 1 ---
        bb = table_top.val().BoundingBox()
        vol = table_top.val().Volume()
        expected_vol = top_length * top_width * top_height
        print(f"[Step 1 - Table Top] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Table Top] Expected:    x={top_length:.6f}, y={top_width:.6f}, z={top_height:.6f}")
        print(f"[Step 1 - Table Top] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Table Top] Faces: {table_top.faces().size()} (expected 6)")
        print(f"[Step 1 - Table Top] {'PASS' if abs(bb.xlen - top_length) < 1e-4 and abs(bb.ylen - top_width) < 1e-4 and abs(bb.zlen - top_height) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create four legs ---
        leg_positions = [
            ( leg_x_offset,  leg_y_offset, leg_z_center),
            (-leg_x_offset,  leg_y_offset, leg_z_center),
            ( leg_x_offset, -leg_y_offset, leg_z_center),
            (-leg_x_offset, -leg_y_offset, leg_z_center),
        ]
    
        legs = []
        for i, (lx, ly, lz) in enumerate(leg_positions):
            leg = cq.Workplane("XY").box(leg_side, leg_side, leg_height).translate((lx, ly, lz))
            legs.append(leg)
            bb_l = leg.val().BoundingBox()
            print(f"[Step 2 - Leg {i+1}] Center approx: ({lx:.5f}, {ly:.5f}, {lz:.5f})")
            print(f"[Step 2 - Leg {i+1}] BBox: x={bb_l.xlen:.5f}, y={bb_l.ylen:.5f}, z={bb_l.zlen:.5f}")
            print(f"[Step 2 - Leg {i+1}] zmin={bb_l.zmin:.5f}, zmax={bb_l.zmax:.5f}")
            print(f"[Step 2 - Leg {i+1}] Expected zmax={top_z_bottom:.6f}")
            print(f"[Step 2 - Leg {i+1}] {'PASS' if abs(bb_l.zmax - top_z_bottom) < 1e-4 else 'MISMATCH: leg top not at table bottom'}")
    
        # --- Step 3: Union all parts ---
        result = table_top
        for leg in legs:
            result = result.union(leg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        top_vol = top_length * top_width * top_height
        leg_vol = leg_side * leg_side * leg_height
        expected_total_vol = top_vol + 4 * leg_vol
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 3 - Union] Expected xlen={top_length:.6f}, ylen={top_width:.6f}")
        expected_zlen = top_height + leg_height
        print(f"[Step 3 - Union] Expected zlen={expected_zlen:.6f}")
        print(f"[Step 3 - Union] Volume: {vol:.8f}, Expected: {expected_total_vol:.8f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Solids: {result.solids().size()}")
        print(f"[Step 3 - Union] BBox PASS: {'PASS' if abs(bb.xlen - top_length) < 1e-4 and abs(bb.ylen - top_width) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 3 - Union] ZLen PASS: {'PASS' if abs(bb.zlen - expected_zlen) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 3 - Union] Volume PASS: {'PASS' if abs(vol - expected_total_vol) / expected_total_vol < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - top_length) < TOL, \
            f"X length: expected {top_length}, got {bb.xlen}"
        assert abs(bb.ylen - top_width) < TOL, \
            f"Y width: expected {top_width}, got {bb.ylen}"
        expected_zlen = top_height + leg_height
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Z height: expected {expected_zlen}, got {bb.zlen}"
    
        # Z extents: bottom of legs to top of table top
        expected_zmin = -(top_height / 2.0 + leg_height)
        expected_zmax = top_height / 2.0
        assert abs(bb.zmin - expected_zmin) < TOL, \
            f"Z min: expected {expected_zmin:.6f}, got {bb.zmin:.6f}"
        assert abs(bb.zmax - expected_zmax) < TOL, \
            f"Z max: expected {expected_zmax:.6f}, got {bb.zmax:.6f}"
    
        # Volume check (legs don't overlap with top since they're below)
        top_vol = top_length * top_width * top_height
        leg_vol = leg_side * leg_side * leg_height
        expected_total_vol = top_vol + 4 * leg_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {actual_vol:.6f}"
    
        # Should be a single solid after union
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        # Leg top faces should align with table bottom
        for i, (lx, ly, lz) in enumerate(leg_positions):
            leg_bb = legs[i].val().BoundingBox()
            assert abs(leg_bb.zmax - top_z_bottom) < TOL, \
                f"Leg {i+1} top z: expected {top_z_bottom:.6f}, got {leg_bb.zmax:.6f}"
    
        # Check that a point inside the table top is inside the solid
        center_top = (0.0, 0.0, 0.0)
        assert result.val().isInside(center_top), \
            "Center of table top should be inside the solid"
    
        # Check that a point inside a leg is inside the solid
        leg_interior = (leg_x_offset, leg_y_offset, leg_z_center)
        assert result.val().isInside(leg_interior), \
            f"Point inside leg 1 should be inside the solid: {leg_interior}"
    
        # Check that a point outside is NOT inside the solid
        outside_point = (0.0, 0.0, top_height / 2.0 + 0.1)
        assert not result.val().isInside(outside_point), \
            "Point above table top should NOT be inside the solid"
    
        print("[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00001817/gpt_generated.stl')
