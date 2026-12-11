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
        hex_circumradius = 15.0       # circumradius of hexagon (vertex to center)
        hex_height = 20.0             # extrusion height of hexagon
        hex_apothem = hex_circumradius * math.cos(math.radians(30))  # ~12.99mm
        cyl_radius = 12.0             # slightly smaller than apothem (~12.99mm)
        cyl_height = hex_height / 2   # half the hexagon height = 10mm
    
        # polygon(6, diameter) uses circumdiameter (vertex-to-vertex)
        hex_circumdiameter = 2 * hex_circumradius  # 30mm
        # The flat-to-flat (apothem-to-apothem) extent in Y
        hex_flat_to_flat = 2 * hex_apothem  # ~25.98mm
    
        print(f"[Params] hex_circumradius={hex_circumradius}, hex_height={hex_height}")
        print(f"[Params] hex_apothem={hex_apothem:.4f}, hex_flat_to_flat={hex_flat_to_flat:.4f}")
        print(f"[Params] cyl_radius={cyl_radius}, cyl_height={cyl_height}")
    
        # --- Step 1: Create hexagon profile and extrude ---
        # polygon(6, diameter) where diameter = 2 * circumradius (vertex-to-vertex)
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_circumdiameter)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex_base.val().BoundingBox()
        vol1 = hex_base.val().Volume()
        # Theoretical volume of regular hexagon prism: (3*sqrt(3)/2) * r^2 * h
        expected_vol1 = (3 * math.sqrt(3) / 2) * (hex_circumradius ** 2) * hex_height
        face_count1 = hex_base.faces().size()
        print(f"[Step 1 - Hex Prism] BoundingBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Hex Prism] Expected bbox: x={hex_circumdiameter:.4f}, y={hex_flat_to_flat:.4f}, z={hex_height:.4f}")
        print(f"[Step 1 - Hex Prism] Volume: {vol1:.4f}, Expected: {expected_vol1:.4f}")
        print(f"[Step 1 - Hex Prism] Face count: {face_count1} (expected: 8 = 2 caps + 6 sides)")
        print(f"[Step 1 - Hex Prism] Z range: zmin={bb1.zmin:.4f}, zmax={bb1.zmax:.4f}")
        x_ok = abs(bb1.xlen - hex_circumdiameter) < 0.01
        y_ok = abs(bb1.ylen - hex_flat_to_flat) < 0.01
        z_ok = abs(bb1.zlen - hex_height) < 0.01
        print(f"[Step 1 - Hex Prism] {'PASS' if x_ok and y_ok and z_ok and face_count1 == 8 else 'MISMATCH'}")
    
        # --- Step 2: Create cylinder on top of hexagon ---
        # The cylinder sits on the top face of the hexagon (z = hex_height)
        # and extends upward by cyl_height
        hex_with_cyl = (
            hex_base
            .faces(">Z")
            .workplane()
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = hex_with_cyl.val().BoundingBox()
        vol2 = hex_with_cyl.val().Volume()
        cyl_vol = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol2 = expected_vol1 + cyl_vol
        face_count2 = hex_with_cyl.faces().size()
        cyl_faces2 = hex_with_cyl.faces("%Cylinder").size()
        print(f"[Step 2 - With Cylinder] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - With Cylinder] Expected total Z height: {hex_height + cyl_height:.4f}")
        print(f"[Step 2 - With Cylinder] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - With Cylinder] Face count: {face_count2}")
        print(f"[Step 2 - With Cylinder] Cylindrical faces: {cyl_faces2} (expected: 1)")
        print(f"[Step 2 - With Cylinder] Z range: zmin={bb2.zmin:.4f}, zmax={bb2.zmax:.4f}")
        z_total_ok = abs(bb2.zlen - (hex_height + cyl_height)) < 0.01
        print(f"[Step 2 - With Cylinder] {'PASS' if z_total_ok and cyl_faces2 == 1 else 'MISMATCH'}")
    
        result = hex_with_cyl
    
        # --- Final object verification ---
        TOL = 0.1
    
        bb = result.val().BoundingBox()
    
        # Z extent: hex_height + cyl_height
        assert abs(bb.zmin) < TOL, \
            f"Z min should be ~0, got {bb.zmin}"
        assert abs(bb.zmax - (hex_height + cyl_height)) < TOL, \
            f"Z max should be {hex_height + cyl_height}, got {bb.zmax}"
        assert abs(bb.zlen - (hex_height + cyl_height)) < TOL, \
            f"Total Z height: expected {hex_height + cyl_height}, got {bb.zlen}"
    
        # X extent: vertex-to-vertex = hex_circumdiameter = 30mm
        assert abs(bb.xlen - hex_circumdiameter) < TOL, \
            f"X extent: expected {hex_circumdiameter}, got {bb.xlen}"
    
        # Y extent: flat-to-flat = 2 * apothem ~= 25.98mm
        assert abs(bb.ylen - hex_flat_to_flat) < TOL, \
            f"Y extent: expected {hex_flat_to_flat:.4f} (flat-to-flat), got {bb.ylen}"
    
        # Volume check: hex prism + cylinder
        vol = result.val().Volume()
        hex_vol = (3 * math.sqrt(3) / 2) * (hex_circumradius ** 2) * hex_height
        cyl_vol = math.pi * (cyl_radius ** 2) * cyl_height
        expected_total_vol = hex_vol + cyl_vol
        assert abs(vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {vol:.2f}"
    
        # Face count: at least 10 faces
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 10, \
            f"Face count: expected at least 10, got {face_count}"
    
        # Cylindrical face check: exactly 1 (the cylinder side)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces}"
    
        # Top face should be at z = hex_height + cyl_height
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - (hex_height + cyl_height)) < TOL, \
            f"Top face Z center: expected {hex_height + cyl_height}, got {top_face_z}"
    
        # Bottom face should be at z = 0
        bot_face_z = result.faces("<Z").val().Center().z
        assert abs(bot_face_z) < TOL, \
            f"Bottom face Z center: expected 0, got {bot_face_z}"
    
        # Cylinder radius must be smaller than hex apothem
        assert cyl_radius < hex_apothem, \
            f"Cylinder radius {cyl_radius} should be < hex apothem {hex_apothem:.4f}"
    
        # Cylinder height must be exactly half of hex height
        assert abs(cyl_height - hex_height / 2) < TOL, \
            f"Cylinder height {cyl_height} should be half of hex height {hex_height}"
    
        # The cylinder should be centered (center of mass X and Y near 0)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be ~0, got {com.x}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y should be ~0, got {com.y}"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Hex prism: circumradius={hex_circumradius}, height={hex_height}")
        print(f"[Final] Cylinder: radius={cyl_radius} (< apothem {hex_apothem:.4f}), height={cyl_height}")
        print(f"[Final] Total volume: {vol:.4f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00980651/gpt_generated.stl')
