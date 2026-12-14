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
        length = 120.0   # long dimension (X)
        width  = 60.0    # wide dimension (Y)
        height = 15.0    # short dimension (Z)
    
        # --- Step 1: Create the rectangular prism ---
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
    
        print(f"[Step 1 - Rectangular Prism] Dimension check: "
              f"{'PASS' if (x_ok and y_ok and z_ok) else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Volume check:    "
              f"{'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Topology check:  "
              f"{'PASS' if (faces_ok and edges_ok and verts_ok) else 'MISMATCH'}")
    
        # --- Debug: Centroid / symmetry check ---
        center = result.val().Center()
        print(f"[Step 1 - Rectangular Prism] Center of mass: "
              f"({center.x:.4f}, {center.y:.4f}, {center.z:.4f})  (expected 0, 0, 0)")
        center_ok = (abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01)
        print(f"[Step 1 - Rectangular Prism] Center check:   "
              f"{'PASS' if center_ok else 'MISMATCH'}")
    
        # --- Debug: Confirm long > wide > short ---
        print(f"[Step 1 - Rectangular Prism] Proportions: "
              f"long({bb.xlen:.1f}) > wide({bb.ylen:.1f}) > short({bb.zlen:.1f}): "
              f"{'PASS' if bb.xlen > bb.ylen > bb.zlen else 'MISMATCH'}")
    
        # --- Debug: Face normals / planar faces ---
        planar_faces = result.faces("%Plane").size()
        print(f"[Step 1 - Rectangular Prism] Planar faces: {planar_faces}  (expected 6)")
        print(f"[Step 1 - Rectangular Prism] Planar face check: "
              f"{'PASS' if planar_faces == 6 else 'MISMATCH'}")
    
        # =========================================================
        # --- Final object verification ---
        # =========================================================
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
    
        # Topology: a rectangular prism has 6 faces, 12 edges, 8 vertices
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
        assert edge_count == 12, \
            f"Edge count: expected 12, got {edge_count}"
        assert vertex_count == 8, \
            f"Vertex count: expected 8, got {vertex_count}"
    
        # All faces are planar (no curved surfaces)
        assert planar_faces == 6, \
            f"Planar face count: expected 6, got {planar_faces}"
    
        # Centered at origin
        assert abs(center.x) < TOL, \
            f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, \
            f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, \
            f"Center Z: expected 0, got {center.z:.4f}"
    
        # Proportions: long > wide > short
        assert bb.xlen > bb.ylen, \
            f"Proportion check: length ({bb.xlen}) should be > width ({bb.ylen})"
        assert bb.ylen > bb.zlen, \
            f"Proportion check: width ({bb.ylen}) should be > height ({bb.zlen})"
    
        # Bounding box extents are symmetric about origin
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X symmetry: xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}"
        assert abs(bb.ymin + bb.ymax) < TOL, \
            f"Y symmetry: ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}"
        assert abs(bb.zmin + bb.zmax) < TOL, \
            f"Z symmetry: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}"
    
        # Top and bottom faces exist at expected Z positions
        top_face_z    = result.faces(">Z").val().Center().z
        bottom_face_z = result.faces("<Z").val().Center().z
        assert abs(top_face_z    - ( height / 2)) < TOL, \
            f"Top face Z center: expected {height/2}, got {top_face_z:.4f}"
        assert abs(bottom_face_z - (-height / 2)) < TOL, \
            f"Bottom face Z center: expected {-height/2}, got {bottom_face_z:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009863/gpt_generated.stl')
