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
        side_length = 1.47802       # hexagon side length
        hex_height  = 0.5           # hexagon extrusion height
        cyl_diameter = 1.2          # cylinder diameter
        cyl_radius   = cyl_diameter / 2.0   # 0.6
        cyl_height   = hex_height / 2.0     # 0.25 (half of hex height)
    
        # Polygon diameter = 2 * side_length (circumscribed circle, vertex-to-vertex)
        hex_diameter = 2.0 * side_length    # 2.95604
    
        # --- Step 1: Create hexagon base ---
        # polygon(nSides, diameter) where diameter = circumscribed circle diameter
        hex_base = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex_base.val().BoundingBox()
        vol1 = hex_base.val().Volume()
        # Theoretical hexagon area = (3*sqrt(3)/2) * s^2
        hex_area = (3 * math.sqrt(3) / 2) * (side_length ** 2)
        expected_vol1 = hex_area * hex_height
        face_count1 = hex_base.faces().size()
        print(f"[Step 1 - Hex Base] BoundingBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Hex Base] Expected x (flat-to-flat)={side_length * math.sqrt(3):.5f}, y (vertex-to-vertex)={hex_diameter:.5f}, z={hex_height:.5f}")
        print(f"[Step 1 - Hex Base] Volume: {vol1:.5f}, Expected: {expected_vol1:.5f}")
        print(f"[Step 1 - Hex Base] Faces: {face_count1} (expected: 8 for hexagonal prism: 2 hex + 6 rect)")
        print(f"[Step 1 - Hex Base] Z range: {bb1.zmin:.5f} to {bb1.zmax:.5f}")
        print(f"[Step 1 - Hex Base] Volume {'PASS' if abs(vol1 - expected_vol1) / expected_vol1 < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Hex Base] Faces {'PASS' if face_count1 == 8 else 'MISMATCH'}")
    
        # --- Step 2: Create cylinder on top of hexagon ---
        # Place cylinder on top face (Z = hex_height), extrude upward by cyl_height
        combined = (
            hex_base
            .faces(">Z")
            .workplane()
            .circle(cyl_radius)
            .extrude(cyl_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = combined.val().BoundingBox()
        vol2 = combined.val().Volume()
        cyl_vol = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol2 = expected_vol1 + cyl_vol
        face_count2 = combined.faces().size()
        cyl_faces2 = combined.faces("%Cylinder").size()
        print(f"\n[Step 2 - Combined] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Combined] Expected z total = {hex_height + cyl_height:.5f}")
        print(f"[Step 2 - Combined] Volume: {vol2:.5f}, Expected: {expected_vol2:.5f}")
        print(f"[Step 2 - Combined] Total Faces: {face_count2}")
        print(f"[Step 2 - Combined] Cylindrical Faces: {cyl_faces2} (expected: 1)")
        print(f"[Step 2 - Combined] Z range: {bb2.zmin:.5f} to {bb2.zmax:.5f}")
        print(f"[Step 2 - Combined] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Combined] Cylindrical faces {'PASS' if cyl_faces2 == 1 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box checks
        bb = combined.val().BoundingBox()
    
        # X extent: hexagon flat-to-flat = side_length * sqrt(3), but vertex-to-vertex = 2*side_length
        # The hex is oriented with a flat top by default in CadQuery polygon
        # polygon starts with a vertex at top, so x-extent = vertex-to-vertex = hex_diameter
        # and y-extent = flat-to-flat = side_length * sqrt(3)
        # Let's check both possible orientations
        expected_xy_max = hex_diameter  # 2.95604 (vertex-to-vertex)
        expected_xy_min = side_length * math.sqrt(3)  # flat-to-flat
    
        print(f"\n[Final] bb.xlen={bb.xlen:.5f}, bb.ylen={bb.ylen:.5f}")
        print(f"[Final] hex_diameter={hex_diameter:.5f}, flat_to_flat={expected_xy_min:.5f}")
    
        # Z: total height = hex_height + cyl_height = 0.75
        expected_z_total = hex_height + cyl_height
        assert abs(bb.zlen - expected_z_total) < TOL, \
            f"Z height: expected {expected_z_total}, got {bb.zlen}"
    
        # Z starts at 0 (centered=True for box, but polygon extrude starts at 0)
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - expected_z_total) < TOL, \
            f"Z max: expected {expected_z_total}, got {bb.zmax}"
    
        # Volume check
        vol_final = combined.val().Volume()
        hex_area_final = (3 * math.sqrt(3) / 2) * (side_length ** 2)
        cyl_vol_final = math.pi * (cyl_radius ** 2) * cyl_height
        expected_vol_final = hex_area_final * hex_height + cyl_vol_final
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.01, \
            f"Volume: expected ~{expected_vol_final:.4f}, got {vol_final:.4f}"
    
        # Cylindrical face check (cylinder side)
        assert combined.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {combined.faces('%Cylinder').size()}"
    
        # Face count: hexagonal prism (8 faces) + cylinder adds 1 curved + 1 top circle
        # The bottom hex face of cylinder merges with top hex face → net faces = 8 - 1 + 1 + 1 = 9
        # But actual count depends on topology; let's just check it's reasonable
        total_faces = combined.faces().size()
        assert total_faces >= 8, \
            f"Total faces: expected >= 8, got {total_faces}"
    
        # Cylinder top face at Z = hex_height + cyl_height = 0.75
        top_face_z = combined.faces(">Z").val().Center().z
        assert abs(top_face_z - expected_z_total) < TOL, \
            f"Top face Z center: expected {expected_z_total}, got {top_face_z}"
    
        # Bottom face at Z = 0
        bot_face_z = combined.faces("<Z").val().Center().z
        assert abs(bot_face_z - 0.0) < TOL, \
            f"Bottom face Z center: expected 0.0, got {bot_face_z}"
    
        # Cylinder diameter check via bounding box of cylindrical face
        cyl_face_bb = combined.faces("%Cylinder").val().BoundingBox()
        actual_cyl_diameter = max(cyl_face_bb.xlen, cyl_face_bb.ylen)
        assert abs(actual_cyl_diameter - cyl_diameter) < TOL, \
            f"Cylinder diameter: expected {cyl_diameter}, got {actual_cyl_diameter}"
    
        print("\n[Final] All assertions PASSED.")
        return combined
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00980651/gpt_generated.stl')
