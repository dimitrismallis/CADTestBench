import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 0.75    # X dimension
        width  = 0.0075  # Y dimension
        height = 0.075   # Z dimension
    
        # --- Step 1: Create the rectangular prism centered at origin ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        print(f"[Step 1 - Box] BoundingBox:")
        print(f"  xlen = {bb.xlen:.6f}  (expected {length:.6f})")
        print(f"  ylen = {bb.ylen:.6f}  (expected {width:.6f})")
        print(f"  zlen = {bb.zlen:.6f}  (expected {height:.6f})")
        print(f"[Step 1 - Box] Volume: {vol:.9f}  (expected {expected_vol:.9f})")
        print(f"[Step 1 - Box] Faces: {face_count}  (expected 6 for a box)")
        print(f"[Step 1 - Box] Edges: {edge_count}  (expected 12 for a box)")
        print(f"[Step 1 - Box] Vertices: {vertex_count}  (expected 8 for a box)")
    
        # Center of bounding box
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        print(f"[Step 1 - Box] Bounding box center: ({cx:.6f}, {cy:.6f}, {cz:.6f})  (expected 0, 0, 0)")
    
        # Extent checks
        x_ok = abs(bb.xlen - length) < 1e-6
        y_ok = abs(bb.ylen - width)  < 1e-6
        z_ok = abs(bb.zlen - height) < 1e-6
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-5
        center_ok = abs(cx) < 1e-6 and abs(cy) < 1e-6 and abs(cz) < 1e-6
    
        print(f"[Step 1 - Box] Dimensions: {'PASS' if (x_ok and y_ok and z_ok) else 'MISMATCH'}")
        print(f"[Step 1 - Box] Volume:     {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Centered:   {'PASS' if center_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Faces/Edges/Verts: {'PASS' if face_count==6 and edge_count==12 and vertex_count==8 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, \
            f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb.zlen}"
    
        # Bounding box extents (centered at origin)
        assert abs(bb.xmin - (-length / 2)) < TOL, \
            f"xmin: expected {-length/2}, got {bb.xmin}"
        assert abs(bb.xmax - ( length / 2)) < TOL, \
            f"xmax: expected {length/2}, got {bb.xmax}"
        assert abs(bb.ymin - (-width / 2)) < TOL, \
            f"ymin: expected {-width/2}, got {bb.ymin}"
        assert abs(bb.ymax - ( width / 2)) < TOL, \
            f"ymax: expected {width/2}, got {bb.ymax}"
        assert abs(bb.zmin - (-height / 2)) < TOL, \
            f"zmin: expected {-height/2}, got {bb.zmin}"
        assert abs(bb.zmax - ( height / 2)) < TOL, \
            f"zmax: expected {height/2}, got {bb.zmax}"
    
        # Volume
        assert abs(vol - expected_vol) / expected_vol < 1e-5, \
            f"Volume: expected {expected_vol:.9f}, got {vol:.9f}"
    
        # Topology: a simple box has 6 faces, 12 edges, 8 vertices
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
        assert edge_count == 12, \
            f"Edge count: expected 12, got {edge_count}"
        assert vertex_count == 8, \
            f"Vertex count: expected 8, got {vertex_count}"
    
        # All faces are planar
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Center of mass at origin
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z}"
    
        # Origin is inside the solid
        assert result.val().isInside((0, 0, 0)), \
            "Origin (0,0,0) should be inside the solid"
    
        # Corner points are on the boundary (just inside)
        half_x, half_y, half_z = length/2, width/2, height/2
        interior_corner = (half_x * 0.99, half_y * 0.99, half_z * 0.99)
        assert result.val().isInside(interior_corner), \
            f"Interior corner {interior_corner} should be inside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00008315/gpt_generated.stl')
