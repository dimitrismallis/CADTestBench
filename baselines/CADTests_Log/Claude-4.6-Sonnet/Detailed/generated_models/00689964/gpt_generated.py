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
        hex_side = 0.61859          # side length of hexagon
        hex_height = 0.214286       # extrusion height of hex head
        bolt_diameter = 0.321427    # diameter of bolt shaft
        bolt_height = 0.75025       # extrusion length of bolt shaft
    
        # For CadQuery polygon(nSides, diameter):
        # diameter = circumradius * 2 = side_length * 2 (for regular hexagon)
        hex_circumdiameter = 2 * hex_side  # = 1.23718
    
        bolt_radius = bolt_diameter / 2.0  # = 0.160714
    
        # --- Step 1: Hexagonal head ---
        # Draw hexagon on XY plane, extrude upward (+Z) by hex_height
        hex_head = (
            cq.Workplane("XY")
            .polygon(6, hex_circumdiameter)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex_head.val().BoundingBox()
        vol1 = hex_head.val().Volume()
        # Expected volume of regular hexagon prism: (3*sqrt(3)/2) * s^2 * h
        expected_hex_vol = (3 * math.sqrt(3) / 2) * (hex_side ** 2) * hex_height
        face_count1 = hex_head.faces().size()
        print(f"[Step 1 - Hex Head] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Hex Head] Expected z (height): {hex_height:.6f}")
        print(f"[Step 1 - Hex Head] Volume: {vol1:.6f}, Expected: {expected_hex_vol:.6f}")
        print(f"[Step 1 - Hex Head] Face count: {face_count1} (expected 8: top+bottom+6 sides)")
        print(f"[Step 1 - Hex Head] Z range: {bb1.zmin:.6f} to {bb1.zmax:.6f}")
        print(f"[Step 1 - Hex Head] xlen={bb1.xlen:.6f}, ylen={bb1.ylen:.6f}")
        print(f"[Step 1 - Hex Head] {'PASS' if abs(bb1.zlen - hex_height) < 0.001 and face_count1 == 8 else 'MISMATCH'}")
    
        # --- Step 2: Bolt shaft ---
        # The bolt shaft extends downward from the bottom face of the hex head (z=0)
        result = (
            hex_head
            .faces("<Z")
            .workplane()
            .circle(bolt_radius)
            .extrude(bolt_height, combine=True)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        expected_cyl_vol = math.pi * (bolt_radius ** 2) * bolt_height
        expected_total_vol = expected_hex_vol + expected_cyl_vol
        print(f"[Step 2 - Bolt Shaft] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Bolt Shaft] Expected total z: {hex_height + bolt_height:.6f}")
        print(f"[Step 2 - Bolt Shaft] Volume: {vol2:.6f}, Expected: {expected_total_vol:.6f}")
        print(f"[Step 2 - Bolt Shaft] Face count: {face_count2}")
        print(f"[Step 2 - Bolt Shaft] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Bolt Shaft] Z range: {bb2.zmin:.6f} to {bb2.zmax:.6f}")
        total_z = hex_height + bolt_height
        print(f"[Step 2 - Bolt Shaft] {'PASS' if abs(bb2.zlen - total_z) < 0.001 and cyl_faces == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
        total_height = hex_height + bolt_height
    
        # Total Z span
        assert abs(bb.zlen - total_height) < TOL, \
            f"Total Z height: expected {total_height:.6f}, got {bb.zlen:.6f}"
    
        # Extrusion goes from z=0 upward to hex_height; bolt goes downward from z=0
        expected_zmax = hex_height        # top of hex head
        expected_zmin = -bolt_height      # bottom of bolt shaft
        assert abs(bb.zmax - expected_zmax) < TOL, \
            f"Z max (top of hex): expected {expected_zmax:.6f}, got {bb.zmax:.6f}"
        assert abs(bb.zmin - expected_zmin) < TOL, \
            f"Z min (bottom of bolt): expected {expected_zmin:.6f}, got {bb.zmin:.6f}"
    
        # X extent: vertex-to-vertex = 2 * side = hex_circumdiameter
        expected_xlen = hex_circumdiameter  # 1.23718
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X extent: expected {expected_xlen:.6f}, got {bb.xlen:.6f}"
    
        # Y extent: flat-to-flat = sqrt(3) * side (hexagon oriented with vertices on X axis)
        expected_ylen = math.sqrt(3) * hex_side  # ~1.07143
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen:.6f}, got {bb.ylen:.6f}"
    
        # Volume check
        vol = result.val().Volume()
        expected_hex_vol_check = (3 * math.sqrt(3) / 2) * (hex_side ** 2) * hex_height
        expected_cyl_vol_check = math.pi * (bolt_radius ** 2) * bolt_height
        expected_total = expected_hex_vol_check + expected_cyl_vol_check
        assert abs(vol - expected_total) / expected_total < 0.01, \
            f"Volume: expected {expected_total:.6f}, got {vol:.6f}"
    
        # Cylindrical face count (bolt shaft lateral surface)
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # The bolt shaft diameter must be smaller than the hex flat-to-flat distance
        hex_flat_to_flat = math.sqrt(3) * hex_side
        assert bolt_diameter < hex_flat_to_flat, \
            f"Bolt diameter {bolt_diameter} should be less than hex flat-to-flat {hex_flat_to_flat:.6f}"
    
        # Check that a point on the bolt shaft axis is inside the solid
        bolt_mid_z = -(bolt_height / 2.0)
        assert result.val().isInside((0, 0, bolt_mid_z)), \
            f"Point (0,0,{bolt_mid_z:.5f}) should be inside the bolt shaft"
    
        # Check that a point in the hex head is inside the solid
        hex_mid_z = hex_height / 2.0
        assert result.val().isInside((0, 0, hex_mid_z)), \
            f"Point (0,0,{hex_mid_z:.5f}) should be inside the hex head"
    
        # Check that a point outside the bolt radius (but at bolt z level) is outside the solid
        outside_bolt_z = bolt_mid_z
        assert not result.val().isInside((0.25, 0, outside_bolt_z)), \
            f"Point (0.25,0,{outside_bolt_z:.5f}) should be outside the bolt shaft"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00689964/gpt_generated.stl')
