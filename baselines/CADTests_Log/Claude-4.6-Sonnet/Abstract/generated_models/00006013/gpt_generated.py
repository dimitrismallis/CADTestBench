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
        rect_length = 200.0   # large rectangle length (X)
        rect_width  = 120.0   # large rectangle width (Y)
        extrude_h   = 5.0     # marginal extrusion height (Z)
    
        # --- Step 1: Create a large rectangle profile on XY plane ---
        result = cq.Workplane("XY").rect(rect_length, rect_width)
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Rectangle Profile] Items on stack: {wire_count}")
        print(f"[Step 1 - Rectangle Profile] Expected: 1 wire on stack")
        print(f"[Step 1 - Rectangle Profile] {'PASS' if wire_count == 1 else 'MISMATCH: unexpected stack size'}")
    
        edge_count = result.edges().size()
        print(f"[Step 1 - Rectangle Profile] Edge count: {edge_count} (expected: 4 for a rectangle)")
        print(f"[Step 1 - Rectangle Profile] {'PASS' if edge_count == 4 else 'MISMATCH: edge count wrong'}")
    
        # --- Step 2: Marginally extrude the rectangle ---
        result = result.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = rect_length * rect_width * extrude_h
        face_count = result.faces().size()
    
        print(f"\n[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    x={rect_length:.2f}, y={rect_width:.2f}, z={extrude_h:.2f}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - rect_length) < 0.01 and abs(bb.ylen - rect_width) < 0.01 and abs(bb.zlen - extrude_h) < 0.01 else 'MISMATCH: bounding box wrong'}")
    
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH: volume wrong'}")
    
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a rectangular box)")
        print(f"[Step 2 - Extrude] {'PASS' if face_count == 6 else 'MISMATCH: face count wrong'}")
    
        # Aspect ratio check
        aspect_xy_z = min(rect_length, rect_width) / extrude_h
        print(f"[Step 2 - Extrude] Aspect ratio (min XY dim / Z): {aspect_xy_z:.1f}x (expected >> 1 for 'marginal' extrusion)")
        print(f"[Step 2 - Extrude] {'PASS' if aspect_xy_z > 10 else 'MISMATCH: extrusion not marginal relative to footprint'}")
    
        # Face direction checks:
        # |Z  → faces whose normal is parallel to Z  → top + bottom (2 faces)
        # #Z  → faces whose normal is perpendicular to Z → 4 side faces
        top_faces    = result.faces(">Z").size()
        bottom_faces = result.faces("<Z").size()
        parallel_z   = result.faces("|Z").size()   # normals parallel to Z → top+bottom = 2
        side_faces   = result.faces("#Z").size()   # normals perpendicular to Z → 4 sides
    
        print(f"[Step 2 - Extrude] Top faces (>Z): {top_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] Bottom faces (<Z): {bottom_faces} (expected: 1)")
        print(f"[Step 2 - Extrude] Faces with normal ||Z (|Z): {parallel_z} (expected: 2 — top+bottom)")
        print(f"[Step 2 - Extrude] Side faces normal ⊥Z (#Z): {side_faces} (expected: 4)")
        print(f"[Step 2 - Extrude] {'PASS' if top_faces == 1 and bottom_faces == 1 and parallel_z == 2 and side_faces == 4 else 'MISMATCH: face direction counts wrong'}")
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Expected CoM:   (0.0000, 0.0000, {extrude_h/2:.4f})")
        print(f"[Step 2 - Extrude] {'PASS' if abs(com.x) < 0.01 and abs(com.y) < 0.01 and abs(com.z - extrude_h/2) < 0.01 else 'MISMATCH: center of mass wrong'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - rect_length) < TOL, \
            f"X length: expected {rect_length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - rect_width) < TOL, \
            f"Y width: expected {rect_width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z height: expected {extrude_h}, got {bb.zlen:.4f}"
    
        # Z extents (extruded upward from XY plane)
        assert abs(bb.zmin) < TOL, \
            f"Z min: expected 0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - extrude_h) < TOL, \
            f"Z max: expected {extrude_h}, got {bb.zmax:.4f}"
    
        # Volume
        expected_vol = rect_length * rect_width * extrude_h
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Total face count (box has exactly 6 faces)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # Top and bottom faces
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Faces with normal parallel to Z (|Z) = top + bottom = 2
        assert result.faces("|Z").size() == 2, \
            f"Faces with normal ||Z: expected 2 (top+bottom), got {result.faces('|Z').size()}"
    
        # Side faces: normals perpendicular to Z (#Z) = 4 sides
        assert result.faces("#Z").size() == 4, \
            f"Side face count (#Z): expected 4, got {result.faces('#Z').size()}"
    
        # No cylindrical faces (pure box)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Aspect ratio: footprint is much larger than height (marginal extrusion)
        assert min(bb.xlen, bb.ylen) / bb.zlen > 10, \
            f"Aspect ratio too small: min(xlen,ylen)/zlen = {min(bb.xlen, bb.ylen)/bb.zlen:.2f}, expected > 10"
    
        # Center of mass at geometric center
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, \
            f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z - extrude_h / 2) < TOL, \
            f"CoM Z: expected {extrude_h/2:.4f}, got {com.z:.4f}"
    
        # Single solid
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00006013/gpt_generated.stl')
