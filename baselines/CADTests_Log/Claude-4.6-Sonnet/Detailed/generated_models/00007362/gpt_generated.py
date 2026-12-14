import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 0.75
        width  = 0.06429
        height = 0.03929
    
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
        print(f"[Step 1 - Box] Volume: {vol:.8f}  (expected {expected_vol:.8f})")
        print(f"[Step 1 - Box] Faces: {face_count}  (expected 6 for a box)")
        print(f"[Step 1 - Box] Edges: {edge_count}  (expected 12 for a box)")
        print(f"[Step 1 - Box] Vertices: {vertex_count}  (expected 8 for a box)")
    
        center = result.val().Center()
        print(f"[Step 1 - Box] Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f})  (expected 0, 0, 0)")
    
        x_ok = abs(bb.xlen - length) < 1e-5
        y_ok = abs(bb.ylen - width)  < 1e-5
        z_ok = abs(bb.zlen - height) < 1e-5
        vol_ok = abs(vol - expected_vol) / expected_vol < 0.001
        center_ok = abs(center.x) < 1e-5 and abs(center.y) < 1e-5 and abs(center.z) < 1e-5
    
        print(f"[Step 1 - Box] Dimensions: {'PASS' if (x_ok and y_ok and z_ok) else 'MISMATCH'}")
        print(f"[Step 1 - Box] Volume:     {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Center:     {'PASS' if center_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Faces:      {'PASS' if face_count == 6 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Edges:      {'PASS' if edge_count == 12 else 'MISMATCH'}")
        print(f"[Step 1 - Box] Vertices:   {'PASS' if vertex_count == 8 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb = result.val().BoundingBox()
    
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
        expected_vol = length * width * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Topology counts (a simple box has 6 faces, 12 edges, 8 vertices)
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # All faces should be planar (no cylinders, spheres, etc.)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass at origin
        center = result.val().Center()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z}"
    
        # Center of bounding box at origin
        cob = result.val().CenterOfBoundBox()
        assert abs(cob.x) < TOL, f"BBox center X: expected 0, got {cob.x}"
        assert abs(cob.y) < TOL, f"BBox center Y: expected 0, got {cob.y}"
        assert abs(cob.z) < TOL, f"BBox center Z: expected 0, got {cob.z}"
    
        # Point inside the solid (origin should be inside)
        assert result.val().isInside((0, 0, 0)), \
            "Origin should be inside the solid"
    
        # Points outside the solid (just beyond each face)
        assert not result.val().isInside((length, 0, 0)), \
            "Point beyond +X face should be outside"
        assert not result.val().isInside((0, width, 0)), \
            "Point beyond +Y face should be outside"
        assert not result.val().isInside((0, 0, height)), \
            "Point beyond +Z face should be outside"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00007362/gpt_generated.stl')
