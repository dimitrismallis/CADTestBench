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
        base_size   = 20.0   # base square side length
        top_size    = 16.0   # top square side length (slightly smaller)
        extrude_h   = 5.0    # extrusion height for each layer
    
        # --- Step 1: Base square — sketch 20x20, extrude 5mm ---
        base = (
            cq.Workplane("XY")
            .rect(base_size, base_size)
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_size * base_size * extrude_h
        print(f"[Step 1 - Base square] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base square] Expected:    x={base_size:.2f}, y={base_size:.2f}, z={extrude_h:.2f}")
        print(f"[Step 1 - Base square] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Base square] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base square] {'PASS' if abs(bb1.xlen - base_size) < 0.01 and abs(bb1.ylen - base_size) < 0.01 and abs(bb1.zlen - extrude_h) < 0.01 else 'MISMATCH: base dimensions wrong'}")
    
        # --- Step 2: Top square — sketch 16x16 on top face, extrude 5mm ---
        # Select the top face of the base, set workplane there, draw smaller square, extrude up
        result = (
            base
            .faces(">Z")
            .workplane()
            .rect(top_size, top_size)
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = (base_size * base_size * extrude_h) + (top_size * top_size * extrude_h)
        face_count = result.faces().size()
        print(f"[Step 2 - Top square] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Top square] Expected:    x={base_size:.2f}, y={base_size:.2f}, z={extrude_h*2:.2f}")
        print(f"[Step 2 - Top square] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Top square] Faces: {face_count}")
        # The combined fused shape has:
        # - 1 bottom face (base bottom, 20x20)
        # - 4 side faces of base (lower 5mm)
        # - 1 step face (coplanar ledge at z=5, annular region — merged into one face with inner boundary)
        # - 4 side faces of top square (upper 5mm)
        # - 1 top face (top square top, 16x16)
        # Total = 1 + 4 + 1 + 4 + 1 = 11 faces
        print(f"[Step 2 - Top square] Expected faces: 11")
        print(f"[Step 2 - Top square] Dim {'PASS' if abs(bb2.xlen - base_size) < 0.01 and abs(bb2.ylen - base_size) < 0.01 and abs(bb2.zlen - extrude_h*2) < 0.01 else 'MISMATCH: combined dimensions wrong'}")
        print(f"[Step 2 - Top square] Volume {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Top square] Faces {'PASS' if face_count == 11 else f'MISMATCH: expected 11, got {face_count}'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - base_size) < TOL, \
            f"Overall X: expected {base_size}, got {bb.xlen}"
        assert abs(bb.ylen - base_size) < TOL, \
            f"Overall Y: expected {base_size}, got {bb.ylen}"
        assert abs(bb.zlen - extrude_h * 2) < TOL, \
            f"Overall Z: expected {extrude_h*2}, got {bb.zlen}"
    
        # Volume: base layer + top layer
        expected_total_vol = (base_size ** 2 * extrude_h) + (top_size ** 2 * extrude_h)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected {expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: 11 faces for a stepped square prism (coplanar step faces merged)
        assert face_count == 11, \
            f"Face count: expected 11, got {face_count}"
    
        # Z extents: bottom at z=0, top at z=10
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_h * 2) < TOL, \
            f"Z max: expected {extrude_h*2}, got {bb.zmax}"
    
        # Centered at XY origin
        assert abs(bb.xmin - (-base_size / 2)) < TOL, \
            f"X min: expected {-base_size/2}, got {bb.xmin}"
        assert abs(bb.xmax - (base_size / 2)) < TOL, \
            f"X max: expected {base_size/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-base_size / 2)) < TOL, \
            f"Y min: expected {-base_size/2}, got {bb.ymin}"
        assert abs(bb.ymax - (base_size / 2)) < TOL, \
            f"Y max: expected {base_size/2}, got {bb.ymax}"
    
        # Top face is the smaller square (16x16)
        top_face_area = result.faces(">Z").val().Area()
        expected_top_area = top_size * top_size
        assert abs(top_face_area - expected_top_area) / expected_top_area < 0.01, \
            f"Top face area: expected {expected_top_area:.2f}, got {top_face_area:.2f}"
    
        # Bottom face is the larger square (20x20)
        bot_face_area = result.faces("<Z").val().Area()
        expected_bot_area = base_size * base_size
        assert abs(bot_face_area - expected_bot_area) / expected_bot_area < 0.01, \
            f"Bottom face area: expected {expected_bot_area:.2f}, got {bot_face_area:.2f}"
    
        # Top face is smaller than bottom face
        assert top_face_area < bot_face_area, \
            f"Top face ({top_face_area:.2f}) should be smaller than bottom face ({bot_face_area:.2f})"
    
        # Center of mass should be at x=0, y=0 (symmetric in XY)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # The step face at z=5 should exist (one planar face at mid-height)
        # Check that a point on the ledge is on the surface (inside the solid boundary)
        # Ledge is at z=5, between x=8 and x=10 (top_size/2=8, base_size/2=10)
        ledge_point = cq.Vector(9.0, 0.0, 5.0)  # on the ledge surface
        # Verify the solid contains a point just below the ledge
        interior_point = (9.0, 0.0, 4.9)
        assert result.val().isInside(interior_point), \
            f"Point {interior_point} should be inside the solid (base layer ledge area)"
    
        # Verify a point above the ledge but outside the top square is NOT inside
        outside_top = (9.0, 0.0, 5.1)
        assert not result.val().isInside(outside_top), \
            f"Point {outside_top} should be outside the solid (above ledge, outside top square)"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00676218/gpt_generated.stl')
