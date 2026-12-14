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
        hex_circumradius = 20.0   # circumradius of hexagon (vertex to center)
        hex_height = 10.0         # extrusion height of hexagon
        sq_side = 18.0            # side length of square
        sq_rotation = 15.0        # rotation angle in degrees (avoids parallel with hex edges)
        sq_height = 8.0           # extrusion height of square tier
    
        # --- Step 1: Draw and extrude the hexagon ---
        # A regular hexagon with 6 sides, polygon() uses diameter (flat-to-flat or vertex-to-vertex?)
        # CadQuery polygon(nSides, diameter) uses circumdiameter (vertex-to-vertex)
        hex_diameter = hex_circumradius * 2  # 40mm vertex-to-vertex
    
        result = (
            cq.Workplane("XY")
            .polygon(6, hex_diameter)
            .extrude(hex_height)
        )
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        # Theoretical volume of regular hexagon: (3*sqrt(3)/2) * r^2 * h
        # where r = circumradius = 20
        hex_area = (3 * math.sqrt(3) / 2) * (hex_circumradius ** 2)
        expected_vol = hex_area * hex_height
        face_count = result.faces().size()
        print(f"[Step 1 - Hexagon] BoundingBox: x={bb.xlen:.3f}, y={bb.ylen:.3f}, z={bb.zlen:.3f}")
        print(f"[Step 1 - Hexagon] Expected bbox: x≈{hex_diameter:.3f}, y≈{hex_circumradius*math.sqrt(3):.3f}, z={hex_height:.3f}")
        print(f"[Step 1 - Hexagon] Volume: {vol:.3f}, Expected: {expected_vol:.3f}")
        print(f"[Step 1 - Hexagon] Face count: {face_count} (expected 8: 2 hex faces + 6 side faces)")
        print(f"[Step 1 - Hexagon] {'PASS' if abs(bb.zlen - hex_height) < 0.01 and face_count == 8 else 'MISMATCH'}")
    
        # --- Step 2: Create the rotated square on top of the hexagon ---
        # Move to the top face of the hexagon, create a workplane there
        # Draw a square of side sq_side, rotated by sq_rotation degrees
        # Use Sketch API for the rotated square
    
        sq_sketch = (
            cq.Sketch()
            .rect(sq_side, sq_side, angle=sq_rotation)
        )
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .placeSketch(sq_sketch)
            .extrude(sq_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        sq_area = sq_side ** 2
        expected_vol2 = expected_vol + sq_area * sq_height
        face_count2 = result.faces().size()
        total_height = hex_height + sq_height
        print(f"[Step 2 - Square tier] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Square tier] Expected total z height: {total_height:.3f}")
        print(f"[Step 2 - Square tier] Volume: {vol2:.3f}, Expected: {expected_vol2:.3f}")
        print(f"[Step 2 - Square tier] Face count: {face_count2}")
        print(f"[Step 2 - Square tier] Z extent: zmin={bb2.zmin:.3f}, zmax={bb2.zmax:.3f}")
        print(f"[Step 2 - Square tier] {'PASS' if abs(bb2.zlen - total_height) < 0.1 else 'MISMATCH: z height wrong'}")
        print(f"[Step 2 - Square tier] {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.05 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: Verify square is rotated (check bounding box of top face) ---
        top_bb = result.faces(">Z").val().BoundingBox()
        # A 18x18 square rotated 15 degrees: diagonal = 18*sqrt(2), projected extents
        # x extent = side*(|cos(15)| + |sin(15)|), same for y
        rot_rad = math.radians(sq_rotation)
        expected_top_xlen = sq_side * (abs(math.cos(rot_rad)) + abs(math.sin(rot_rad)))
        expected_top_ylen = sq_side * (abs(math.cos(rot_rad)) + abs(math.sin(rot_rad)))
        print(f"[Step 2 - Square top face] BBox: x={top_bb.xlen:.3f}, y={top_bb.ylen:.3f}")
        print(f"[Step 2 - Square top face] Expected rotated extents: x≈{expected_top_xlen:.3f}, y≈{expected_top_ylen:.3f}")
        print(f"[Step 2 - Square top face] {'PASS' if abs(top_bb.xlen - expected_top_xlen) < 0.1 else 'MISMATCH: top face x extent wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # 1. Overall bounding box Z height
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.zlen - (hex_height + sq_height)) < TOL, \
            f"Total Z height: expected {hex_height + sq_height}, got {bb_final.zlen}"
    
        # 2. Z starts at 0 (base of hexagon)
        assert abs(bb_final.zmin) < TOL, \
            f"Z min should be 0, got {bb_final.zmin}"
    
        # 3. Z max at top of square
        assert abs(bb_final.zmax - (hex_height + sq_height)) < TOL, \
            f"Z max: expected {hex_height + sq_height}, got {bb_final.zmax}"
    
        # 4. Volume check: hexagon base + square tier
        hex_area_check = (3 * math.sqrt(3) / 2) * (hex_circumradius ** 2)
        sq_area_check = sq_side ** 2
        expected_total_vol = hex_area_check * hex_height + sq_area_check * sq_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.02, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # 5. The top face (square) bounding box should reflect rotation
        top_face_bb = result.faces(">Z").val().BoundingBox()
        rot_rad_check = math.radians(sq_rotation)
        expected_rotated_extent = sq_side * (abs(math.cos(rot_rad_check)) + abs(math.sin(rot_rad_check)))
        assert abs(top_face_bb.xlen - expected_rotated_extent) < TOL, \
            f"Top face X extent (rotated square): expected {expected_rotated_extent:.3f}, got {top_face_bb.xlen:.3f}"
        assert abs(top_face_bb.ylen - expected_rotated_extent) < TOL, \
            f"Top face Y extent (rotated square): expected {expected_rotated_extent:.3f}, got {top_face_bb.ylen:.3f}"
    
        # 6. The square tier top face should be smaller than the hexagon base
        hex_flat_to_flat = hex_circumradius * math.sqrt(3)  # ~34.64mm
        assert top_face_bb.xlen < hex_flat_to_flat, \
            f"Square top face should be smaller than hexagon: {top_face_bb.xlen:.3f} vs {hex_flat_to_flat:.3f}"
    
        # 7. The object should be centered at x=0, y=0
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Object should be centered at x=0, got {center.x:.3f}"
        assert abs(center.y) < TOL, f"Object should be centered at y=0, got {center.y:.3f}"
    
        # 8. Face count: hexagon (8 faces) + square prism adds 4 side faces + 1 top + interface
        # The hexagon top face is now interior (shared with square base), so total faces:
        # Bottom hex face (1) + 6 hex sides + 4 sq sides + 1 sq top = 12 faces minimum
        total_faces = result.faces().size()
        print(f"[Final] Total face count: {total_faces}")
        assert total_faces >= 12, \
            f"Expected at least 12 faces for tiered object, got {total_faces}"
    
        # 9. Two distinct solids should NOT exist — it should be one unified solid
        solid_count = result.solids().size()
        assert solid_count == 1, \
            f"Expected 1 unified solid, got {solid_count}"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Volume: {actual_vol:.3f}")
        print(f"[Final] BBox: {bb_final.xlen:.3f} x {bb_final.ylen:.3f} x {bb_final.zlen:.3f}")
        print(f"[Final] Faces: {total_faces}, Solids: {solid_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997785/gpt_generated.stl')
