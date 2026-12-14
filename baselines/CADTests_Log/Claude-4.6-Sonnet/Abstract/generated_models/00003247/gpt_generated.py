import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 100.0   # long axis (X)
        width  = 20.0    # Y dimension
        height = 20.0    # Z dimension
    
        # --- Step 1: Create the long rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
        expected_vol = length * width * height
    
        print(f"[Step 1 - Rectangular Prism] BoundingBox:")
        print(f"  xlen = {bb.xlen:.4f}  (expected {length})")
        print(f"  ylen = {bb.ylen:.4f}  (expected {width})")
        print(f"  zlen = {bb.zlen:.4f}  (expected {height})")
        print(f"[Step 1 - Rectangular Prism] Volume: {vol:.4f}  (expected {expected_vol:.4f})")
        print(f"[Step 1 - Rectangular Prism] Faces:    {face_count}  (expected 6 for a box)")
        print(f"[Step 1 - Rectangular Prism] Edges:    {edge_count}  (expected 12 for a box)")
        print(f"[Step 1 - Rectangular Prism] Vertices: {vertex_count}  (expected 8 for a box)")
    
        x_ok  = abs(bb.xlen - length) < 0.01
        y_ok  = abs(bb.ylen - width)  < 0.01
        z_ok  = abs(bb.zlen - height) < 0.01
        vol_ok = abs(vol - expected_vol) < 0.01
        faces_ok = face_count == 6
        edges_ok = edge_count == 12
        verts_ok = vertex_count == 8
    
        print(f"[Step 1 - Rectangular Prism] xlen  : {'PASS' if x_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] ylen  : {'PASS' if y_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] zlen  : {'PASS' if z_ok   else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] volume: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] faces : {'PASS' if faces_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] edges : {'PASS' if edges_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] verts : {'PASS' if verts_ok else 'MISMATCH'}")
    
        # --- Step 2: Verify center of mass is at origin (box is centered by default) ---
        center = cq.Shape.centerOfMass(result.val())
        cx_ok = abs(center.x) < 0.01
        cy_ok = abs(center.y) < 0.01
        cz_ok = abs(center.z) < 0.01
    
        print(f"[Step 2 - Center of Mass] Center: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 2 - Center of Mass] cx: {'PASS' if cx_ok else 'MISMATCH'}")
        print(f"[Step 2 - Center of Mass] cy: {'PASS' if cy_ok else 'MISMATCH'}")
        print(f"[Step 2 - Center of Mass] cz: {'PASS' if cz_ok else 'MISMATCH'}")
    
        # --- Step 3: Verify face types (all 6 faces should be planar) ---
        planar_face_count = result.faces("%Plane").size()
        print(f"[Step 3 - Face Types] Planar faces: {planar_face_count}  (expected 6)")
        print(f"[Step 3 - Face Types] {'PASS' if planar_face_count == 6 else 'MISMATCH'}")
    
        # --- Step 4: Verify the long axis is indeed the longest dimension ---
        is_long = bb.xlen > bb.ylen and bb.xlen > bb.zlen
        print(f"[Step 4 - Long Axis] xlen ({bb.xlen:.2f}) > ylen ({bb.ylen:.2f}) and zlen ({bb.zlen:.2f}): {'PASS' if is_long else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, \
            f"X dimension: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y dimension: expected {width}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z dimension: expected {height}, got {bb.zlen:.4f}"
    
        # Volume
        assert abs(vol - expected_vol) < TOL, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Topology counts
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
        assert edge_count == 12, \
            f"Edge count: expected 12, got {edge_count}"
        assert vertex_count == 8, \
            f"Vertex count: expected 8, got {vertex_count}"
    
        # All faces are planar
        assert planar_face_count == 6, \
            f"Planar face count: expected 6, got {planar_face_count}"
    
        # Center of mass at origin
        assert abs(center.x) < TOL, \
            f"Center of mass X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, \
            f"Center of mass Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, \
            f"Center of mass Z: expected 0, got {center.z:.4f}"
    
        # Long axis is the longest
        assert bb.xlen > bb.ylen, \
            f"Long axis check: xlen ({bb.xlen}) should be > ylen ({bb.ylen})"
        assert bb.xlen > bb.zlen, \
            f"Long axis check: xlen ({bb.xlen}) should be > zlen ({bb.zlen})"
    
        # Aspect ratio: length should be at least 3× the other dimensions
        assert bb.xlen / bb.ylen >= 3.0, \
            f"Aspect ratio X/Y: expected >= 3.0, got {bb.xlen / bb.ylen:.2f}"
        assert bb.xlen / bb.zlen >= 3.0, \
            f"Aspect ratio X/Z: expected >= 3.0, got {bb.xlen / bb.zlen:.2f}"
    
        # Confirm the solid is a single solid
        solid_count = result.solids().size()
        assert solid_count == 1, \
            f"Solid count: expected 1, got {solid_count}"
    
        # Confirm interior point is inside the solid
        interior_point = (0.0, 0.0, 0.0)
        assert result.val().isInside(interior_point), \
            f"Interior point {interior_point} should be inside the solid"
    
        # Confirm exterior point is outside the solid
        exterior_point = (200.0, 200.0, 200.0)
        assert not result.val().isInside(exterior_point), \
            f"Exterior point {exterior_point} should be outside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00003247/gpt_generated.stl')
