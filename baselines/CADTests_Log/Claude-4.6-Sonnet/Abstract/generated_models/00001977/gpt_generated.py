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
        side = 40.0       # side length of equilateral triangle (mm)
        height = 20.0     # extrusion height (mm)
    
        # Equilateral triangle vertices centered at origin:
        # Place one vertex at top, two at bottom-left and bottom-right
        # Circumradius R = side / sqrt(3)
        R = side / math.sqrt(3)
        # Vertices:
        # Top:          (0,  R)
        # Bottom-left:  (-side/2, -R/2)
        # Bottom-right: ( side/2, -R/2)
        v0 = (0.0,          R)
        v1 = (-side / 2.0, -R / 2.0)
        v2 = ( side / 2.0, -R / 2.0)
    
        print(f"[Params] side={side}, height={height}, R={R:.4f}")
        print(f"[Params] v0={v0}, v1={v1}, v2={v2}")
    
        # --- Step 1: Draw the triangle profile on XY plane ---
        profile = (
            cq.Workplane("XY")
            .moveTo(v0[0], v0[1])
            .lineTo(v1[0], v1[1])
            .lineTo(v2[0], v2[1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = profile.wires().size()
        print(f"[Step 1 - Triangle profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Triangle profile] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the triangle profile ---
        result = profile.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        # Expected bounding box:
        # X: from -side/2 to +side/2  => xlen = side = 40
        # Y: from -R/2 to R           => ylen = R + R/2 = 3R/2
        expected_xlen = side
        expected_ylen = R * 1.5   # = 3R/2
        expected_zlen = height
    
        # Expected volume: area of equilateral triangle * height
        # Area = (sqrt(3)/4) * side^2
        tri_area = (math.sqrt(3) / 4.0) * side ** 2
        expected_vol = tri_area * height
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BB: x={expected_xlen:.4f}, y={expected_ylen:.4f}, z={expected_zlen:.4f}")
        print(f"[Step 2 - Extrude] BB X: {'PASS' if abs(bb.xlen - expected_xlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Y: {'PASS' if abs(bb.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BB Z: {'PASS' if abs(bb.zlen - expected_zlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces: {face_count} (expected: 5 — 2 triangular + 3 rectangular)")
        print(f"[Step 2 - Extrude] Faces: {'PASS' if face_count == 5 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Edges: {edge_count} (expected: 9 — 3 bottom + 3 top + 3 vertical)")
        print(f"[Step 2 - Extrude] Edges: {'PASS' if edge_count == 9 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Vertices: {vertex_count} (expected: 6)")
        print(f"[Step 2 - Extrude] Vertices: {'PASS' if vertex_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Face type breakdown ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 5 — all faces are planar for a prism)")
        print(f"[Step 2 - Extrude] Planar faces: {'PASS' if planar_faces == 5 else 'MISMATCH'}")
    
        # --- Debug: Z-extent faces ---
        top_face_count = result.faces(">Z").size()
        bot_face_count = result.faces("<Z").size()
        print(f"[Step 2 - Extrude] Top face (>Z): {top_face_count} (expected: 1)")
        print(f"[Step 2 - Extrude] Bottom face (<Z): {bot_face_count} (expected: 1)")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box
        assert abs(bb.xlen - expected_xlen) < TOL, \
            f"X length: expected {expected_xlen:.4f}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y length: expected {expected_ylen:.4f}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Z length: expected {expected_zlen:.4f}, got {bb.zlen:.4f}"
    
        # Volume
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Face count: 2 triangular caps + 3 rectangular sides = 5
        assert face_count == 5, \
            f"Face count: expected 5, got {face_count}"
    
        # Edge count: 3 bottom + 3 top + 3 vertical = 9
        assert edge_count == 9, \
            f"Edge count: expected 9, got {edge_count}"
    
        # Vertex count: 3 bottom + 3 top = 6
        assert vertex_count == 6, \
            f"Vertex count: expected 6, got {vertex_count}"
    
        # All faces are planar (triangular prism has no curved faces)
        assert planar_faces == 5, \
            f"Planar face count: expected 5, got {planar_faces}"
    
        # Z extents
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - height) < TOL, \
            f"Z max: expected {height}, got {bb.zmax:.4f}"
    
        # Center of mass should be at (0, 0, height/2) approximately
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.4f}, {com.y:.4f}, {com.z:.4f})")
        assert abs(com.z - height / 2.0) < TOL, \
            f"CoM Z: expected {height/2.0}, got {com.z:.4f}"
        assert abs(com.x - 0.0) < TOL, \
            f"CoM X: expected 0.0, got {com.x:.4f}"
    
        # Point inside the solid (centroid of triangle at mid-height)
        # Centroid of equilateral triangle centered at origin = (0, 0)
        inside_pt = (0.0, 0.0, height / 2.0)
        assert result.val().isInside(inside_pt), \
            f"Point {inside_pt} should be inside the solid"
    
        # Point outside the solid
        outside_pt = (side, side, height / 2.0)
        assert not result.val().isInside(outside_pt), \
            f"Point {outside_pt} should be outside the solid"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00001977/gpt_generated.stl')
