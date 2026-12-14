import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create a 0.25 x 0.25 square profile on XY plane ---
        result = cq.Workplane("XY").rect(0.25, 0.25)
    
        # --- Debug: Step 1 ---
        wires = result.wires().size()
        print(f"[Step 1 - Square Profile] Wire count: {wires} (expected: 1)")
        print(f"[Step 1 - Square Profile] {'PASS' if wires == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the square 0.5 units in Z ---
        result = result.extrude(0.5)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.25 * 0.25 * 0.5
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected:    x=0.2500, y=0.2500, z=0.5000")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a rectangular prism)")
        print(f"[Step 2 - Extrude] BBox X: {'PASS' if abs(bb.xlen - 0.25) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y: {'PASS' if abs(bb.ylen - 0.25) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z: {'PASS' if abs(bb.zlen - 0.50) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume: {'PASS' if abs(vol - expected_vol) < 1e-6 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces:  {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Face direction breakdown ---
        top_face   = result.faces(">Z").size()
        bot_face   = result.faces("<Z").size()
        pos_x_face = result.faces("+X").size()
        neg_x_face = result.faces("-X").size()
        pos_y_face = result.faces("+Y").size()
        neg_y_face = result.faces("-Y").size()
        parallel_z = result.faces("|Z").size()
        perp_z     = result.faces("#Z").size()
        print(f"[Step 2 - Extrude] Top face (+Z): {top_face} (expected: 1)")
        print(f"[Step 2 - Extrude] Bottom face (-Z): {bot_face} (expected: 1)")
        print(f"[Step 2 - Extrude] +X face: {pos_x_face} (expected: 1)")
        print(f"[Step 2 - Extrude] -X face: {neg_x_face} (expected: 1)")
        print(f"[Step 2 - Extrude] +Y face: {pos_y_face} (expected: 1)")
        print(f"[Step 2 - Extrude] -Y face: {neg_y_face} (expected: 1)")
        print(f"[Step 2 - Extrude] |Z (parallel to Z axis): {parallel_z}")
        print(f"[Step 2 - Extrude] #Z (perpendicular to Z): {perp_z}")
        side_faces_total = pos_x_face + neg_x_face + pos_y_face + neg_y_face
        print(f"[Step 2 - Extrude] Total side faces (+X,-X,+Y,-Y): {side_faces_total} (expected: 4)")
        print(f"[Step 2 - Extrude] Sides: {'PASS' if side_faces_total == 4 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Edge and vertex checks ---
        edge_count   = result.edges().size()
        vertex_count = result.vertices().size()
        print(f"[Step 2 - Extrude] Edge count: {edge_count} (expected: 12)")
        print(f"[Step 2 - Extrude] Vertex count: {vertex_count} (expected: 8)")
        print(f"[Step 2 - Extrude] Edges:    {'PASS' if edge_count == 12 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Vertices: {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # --- Debug: Step 2 - Center of mass ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        print(f"[Step 2 - Extrude] Expected CoM:   (0.0000, 0.0000, 0.2500)")
        print(f"[Step 2 - Extrude] CoM: {'PASS' if abs(com.x) < 1e-4 and abs(com.y) < 1e-4 and abs(com.z - 0.25) < 1e-4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 0.25) < TOL, f"X dimension: expected 0.25, got {bb.xlen}"
        assert abs(bb.ylen - 0.25) < TOL, f"Y dimension: expected 0.25, got {bb.ylen}"
        assert abs(bb.zlen - 0.50) < TOL, f"Z dimension: expected 0.50, got {bb.zlen}"
    
        # Bounding box extents (rect is centered on XY, extrude goes +Z from Z=0)
        assert abs(bb.xmin - (-0.125)) < TOL, f"xmin: expected -0.125, got {bb.xmin}"
        assert abs(bb.xmax -   0.125)  < TOL, f"xmax: expected  0.125, got {bb.xmax}"
        assert abs(bb.ymin - (-0.125)) < TOL, f"ymin: expected -0.125, got {bb.ymin}"
        assert abs(bb.ymax -   0.125)  < TOL, f"ymax: expected  0.125, got {bb.ymax}"
        assert abs(bb.zmin -   0.0)    < TOL, f"zmin: expected  0.000, got {bb.zmin}"
        assert abs(bb.zmax -   0.5)    < TOL, f"zmax: expected  0.500, got {bb.zmax}"
    
        # Volume
        expected_vol = 0.25 * 0.25 * 0.5
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Total face, edge, vertex counts
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Top and bottom faces
        assert result.faces(">Z").size() == 1, \
            f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, \
            f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        # Four side faces verified individually by direction
        assert result.faces("+X").size() == 1, \
            f"+X face count: expected 1, got {result.faces('+X').size()}"
        assert result.faces("-X").size() == 1, \
            f"-X face count: expected 1, got {result.faces('-X').size()}"
        assert result.faces("+Y").size() == 1, \
            f"+Y face count: expected 1, got {result.faces('+Y').size()}"
        assert result.faces("-Y").size() == 1, \
            f"-Y face count: expected 1, got {result.faces('-Y').size()}"
    
        # Center of mass
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL,        f"CoM X: expected 0.0, got {com.x}"
        assert abs(com.y) < TOL,        f"CoM Y: expected 0.0, got {com.y}"
        assert abs(com.z - 0.25) < TOL, f"CoM Z: expected 0.25, got {com.z}"
    
        # No cylindrical faces (it's a pure rectangular prism)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520974/gpt_generated.stl')
