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
        hex_radius = 8.0        # circumradius of hexagon (vertex to center)
        head_height = 5.0       # height of hex head
        shaft_radius = 4.0      # radius of cylindrical shaft
        shaft_length = 20.0     # length of shaft below hex head
    
        # --- Step 1: Create hexagonal head ---
        # Draw a regular hexagon (6-sided polygon) and extrude it upward
        hex_head = (
            cq.Workplane("XY")
            .polygon(6, hex_radius * 2)   # polygon takes nSides and diameter
            .extrude(head_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = hex_head.val().BoundingBox()
        vol1 = hex_head.val().Volume()
        # Theoretical volume of regular hexagon: (3*sqrt(3)/2) * r^2 * h
        # where r is the circumradius
        expected_hex_vol = (3 * math.sqrt(3) / 2) * (hex_radius ** 2) * head_height
        face_count1 = hex_head.faces().size()
        print(f"[Step 1 - Hex Head] BoundingBox: x={bb1.xlen:.3f}, y={bb1.ylen:.3f}, z={bb1.zlen:.3f}")
        print(f"[Step 1 - Hex Head] Expected BBox approx: x={hex_radius*2:.3f}, y={hex_radius*math.sqrt(3):.3f}, z={head_height:.3f}")
        print(f"[Step 1 - Hex Head] Volume: {vol1:.3f}, Expected: {expected_hex_vol:.3f}")
        print(f"[Step 1 - Hex Head] Face count: {face_count1} (expected: 8 = 6 sides + top + bottom)")
        print(f"[Step 1 - Hex Head] Z range: {bb1.zmin:.3f} to {bb1.zmax:.3f}")
        print(f"[Step 1 - Hex Head] {'PASS' if abs(bb1.zlen - head_height) < 0.01 and face_count1 == 8 else 'MISMATCH'}")
    
        # --- Step 2: Create cylindrical shaft ---
        # Draw a circle centered at origin on the XY plane (bottom of hex head)
        # and extrude it downward (shaft hangs below the hex head)
        shaft = (
            cq.Workplane("XY")
            .circle(shaft_radius)
            .extrude(shaft_length)
        )
    
        # --- Debug: Step 2 ---
        bb2 = shaft.val().BoundingBox()
        vol2 = shaft.val().Volume()
        expected_shaft_vol = math.pi * (shaft_radius ** 2) * shaft_length
        face_count2 = shaft.faces().size()
        cyl_faces2 = shaft.faces("%Cylinder").size()
        print(f"\n[Step 2 - Shaft] BoundingBox: x={bb2.xlen:.3f}, y={bb2.ylen:.3f}, z={bb2.zlen:.3f}")
        print(f"[Step 2 - Shaft] Expected BBox: x={shaft_radius*2:.3f}, y={shaft_radius*2:.3f}, z={shaft_length:.3f}")
        print(f"[Step 2 - Shaft] Volume: {vol2:.3f}, Expected: {expected_shaft_vol:.3f}")
        print(f"[Step 2 - Shaft] Face count: {face_count2} (expected: 3 = 1 cylinder + top + bottom)")
        print(f"[Step 2 - Shaft] Cylindrical faces: {cyl_faces2} (expected: 1)")
        print(f"[Step 2 - Shaft] {'PASS' if abs(bb2.xlen - shaft_radius*2) < 0.01 and face_count2 == 3 else 'MISMATCH'}")
    
        # --- Step 3: Union hex head and shaft ---
        # The hex head sits on top of the shaft.
        # Hex head: z from 0 to head_height (already extruded upward)
        # Shaft: currently z from 0 to shaft_length (extruded upward)
        # We need shaft to go downward from z=0.
        # Strategy: move shaft down by shaft_length so it occupies z = -shaft_length to 0
        shaft_positioned = shaft.translate((0, 0, -shaft_length))
    
        # --- Debug: Step 3 (shaft positioned) ---
        bb3 = shaft_positioned.val().BoundingBox()
        print(f"\n[Step 3 - Shaft Positioned] BoundingBox: x={bb3.xlen:.3f}, y={bb3.ylen:.3f}, z={bb3.zlen:.3f}")
        print(f"[Step 3 - Shaft Positioned] Z range: {bb3.zmin:.3f} to {bb3.zmax:.3f}")
        print(f"[Step 3 - Shaft Positioned] Expected Z: {-shaft_length:.3f} to 0.000")
        print(f"[Step 3 - Shaft Positioned] {'PASS' if abs(bb3.zmin - (-shaft_length)) < 0.01 and abs(bb3.zmax) < 0.01 else 'MISMATCH'}")
    
        # --- Step 4: Union the two parts ---
        result = hex_head.union(shaft_positioned)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        face_count4 = result.faces().size()
        cyl_faces4 = result.faces("%Cylinder").size()
        plane_faces4 = result.faces("%Plane").size()
        expected_total_vol = expected_hex_vol + expected_shaft_vol
        print(f"\n[Step 4 - Union] BoundingBox: x={bb4.xlen:.3f}, y={bb4.ylen:.3f}, z={bb4.zlen:.3f}")
        print(f"[Step 4 - Union] Expected total Z span: {head_height + shaft_length:.3f}")
        print(f"[Step 4 - Union] Z range: {bb4.zmin:.3f} to {bb4.zmax:.3f}")
        print(f"[Step 4 - Union] Volume: {vol4:.3f}, Expected approx: {expected_total_vol:.3f}")
        print(f"[Step 4 - Union] Face count: {face_count4}")
        print(f"[Step 4 - Union] Cylindrical faces: {cyl_faces4} (expected: 1)")
        print(f"[Step 4 - Union] Planar faces: {plane_faces4}")
        print(f"[Step 4 - Union] {'PASS' if abs(bb4.zlen - (head_height + shaft_length)) < 0.01 else 'MISMATCH: Z span wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Overall bounding box
        bb = result.val().BoundingBox()
        assert abs(bb.zlen - (head_height + shaft_length)) < TOL, \
            f"Total Z span: expected {head_height + shaft_length}, got {bb.zlen}"
        assert abs(bb.zmin - (-shaft_length)) < TOL, \
            f"Z min: expected {-shaft_length}, got {bb.zmin}"
        assert abs(bb.zmax - head_height) < TOL, \
            f"Z max: expected {head_height}, got {bb.zmax}"
    
        # The hex head width should be approximately hex_radius * 2 (diameter)
        # flat-to-flat = hex_radius * sqrt(3), vertex-to-vertex = hex_radius * 2
        assert bb.xlen <= hex_radius * 2 + TOL, \
            f"X span should be <= hex diameter {hex_radius*2}, got {bb.xlen}"
        assert bb.ylen <= hex_radius * 2 + TOL, \
            f"Y span should be <= hex diameter {hex_radius*2}, got {bb.ylen}"
    
        # Volume: union volume should be less than sum (shaft overlaps with hex base)
        # but shaft radius < hex inscribed radius so no overlap at base
        # hex inscribed radius (apothem) = hex_radius * sqrt(3)/2 ≈ 6.93mm > shaft_radius=4mm
        # So shaft fits entirely within hex footprint at z=0 → no overlap → volumes add
        vol = result.val().Volume()
        assert vol > expected_shaft_vol, \
            f"Total volume should exceed shaft volume {expected_shaft_vol:.2f}, got {vol:.2f}"
        assert vol > expected_hex_vol, \
            f"Total volume should exceed hex volume {expected_hex_vol:.2f}, got {vol:.2f}"
        assert abs(vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Total volume: expected ~{expected_total_vol:.2f}, got {vol:.2f}"
    
        # Cylindrical face (shaft surface)
        assert result.faces("%Cylinder").size() >= 1, \
            f"Expected at least 1 cylindrical face, got {result.faces('%Cylinder').size()}"
    
        # The object should have a top face at z = head_height
        top_faces = result.faces(">Z")
        assert top_faces.size() >= 1, "Expected at least 1 top face"
        top_bb = top_faces.val().BoundingBox()
        assert abs(top_bb.zmax - head_height) < TOL, \
            f"Top face Z: expected {head_height}, got {top_bb.zmax}"
    
        # The object should have a bottom face at z = -shaft_length
        bot_faces = result.faces("<Z")
        assert bot_faces.size() >= 1, "Expected at least 1 bottom face"
        bot_bb = bot_faces.val().BoundingBox()
        assert abs(bot_bb.zmin - (-shaft_length)) < TOL, \
            f"Bottom face Z: expected {-shaft_length}, got {bot_bb.zmin}"
    
        # Check that a point inside the shaft is inside the solid
        shaft_interior = (0.0, 0.0, -shaft_length / 2)
        assert result.val().isInside(shaft_interior), \
            f"Point {shaft_interior} should be inside the shaft"
    
        # Check that a point inside the hex head is inside the solid
        hex_interior = (0.0, 0.0, head_height / 2)
        assert result.val().isInside(hex_interior), \
            f"Point {hex_interior} should be inside the hex head"
    
        # Check that a point outside the hex head (but at hex head height) is outside
        outside_point = (hex_radius * 1.5, 0.0, head_height / 2)
        assert not result.val().isInside(outside_point), \
            f"Point {outside_point} should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00689964/gpt_generated.stl')
