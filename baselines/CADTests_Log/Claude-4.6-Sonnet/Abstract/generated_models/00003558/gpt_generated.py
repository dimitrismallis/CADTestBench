import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length = 80.0   # X dimension
        width  = 50.0   # Y dimension
        height = 30.0   # Z dimension
    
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
        v_ok  = abs(vol - expected_vol) < 0.01
        f_ok  = face_count == 6
        e_ok  = edge_count == 12
        vt_ok = vertex_count == 8
    
        print(f"[Step 1 - Rectangular Prism] Dimension check: {'PASS' if (x_ok and y_ok and z_ok) else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Volume check:    {'PASS' if v_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Face check:      {'PASS' if f_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Edge check:      {'PASS' if e_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Vertex check:    {'PASS' if vt_ok else 'MISMATCH'}")
    
        # --- Debug: Center of mass (should be at origin for a centered box) ---
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Rectangular Prism] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 1 - Rectangular Prism] Center check:   {'PASS' if (abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01) else 'MISMATCH'}")
    
        # --- Debug: Bounding box extents (centered box spans ±half in each axis) ---
        print(f"[Step 1 - Rectangular Prism] xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}  (expected {-length/2:.4f} to {length/2:.4f})")
        print(f"[Step 1 - Rectangular Prism] ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}  (expected {-width/2:.4f} to {width/2:.4f})")
        print(f"[Step 1 - Rectangular Prism] zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}  (expected {-height/2:.4f} to {height/2:.4f})")
    
        # --- Debug: Interior/exterior point checks ---
        origin_inside = result.val().isInside((0, 0, 0))
        outside_point_inside = result.val().isInside((length, width, height))
        print(f"[Step 1 - Rectangular Prism] Origin inside solid: {origin_inside}  (expected True)")
        print(f"[Step 1 - Rectangular Prism] Far exterior point inside solid: {outside_point_inside}  (expected False)")
        print(f"[Step 1 - Rectangular Prism] Interior check: {'PASS' if origin_inside else 'MISMATCH'}")
        print(f"[Step 1 - Rectangular Prism] Exterior check: {'PASS' if not outside_point_inside else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - width)  < TOL, f"Y width:  expected {width},  got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen:.4f}"
    
        # Bounding box extents (box is centered at origin)
        assert abs(bb.xmin - (-length / 2)) < TOL, f"xmin: expected {-length/2}, got {bb.xmin:.4f}"
        assert abs(bb.xmax - ( length / 2)) < TOL, f"xmax: expected { length/2}, got {bb.xmax:.4f}"
        assert abs(bb.ymin - (-width  / 2)) < TOL, f"ymin: expected {-width/2},  got {bb.ymin:.4f}"
        assert abs(bb.ymax - ( width  / 2)) < TOL, f"ymax: expected { width/2},  got {bb.ymax:.4f}"
        assert abs(bb.zmin - (-height / 2)) < TOL, f"zmin: expected {-height/2}, got {bb.zmin:.4f}"
        assert abs(bb.zmax - ( height / 2)) < TOL, f"zmax: expected { height/2}, got {bb.zmax:.4f}"
    
        # Volume
        assert abs(vol - expected_vol) < TOL, f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Topology counts (a rectangular prism has 6 faces, 12 edges, 8 vertices)
        assert face_count   == 6,  f"Face count:   expected 6,  got {face_count}"
        assert edge_count   == 12, f"Edge count:   expected 12, got {edge_count}"
        assert vertex_count == 8,  f"Vertex count: expected 8,  got {vertex_count}"
    
        # All faces are planar
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count == 6, f"Planar faces: expected 6, got {planar_face_count}"
    
        # All edges are straight lines
        line_edge_count = result.edges("%Line").size()
        assert line_edge_count == 12, f"Line edges: expected 12, got {line_edge_count}"
    
        # Center of mass at origin
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.4f}"
    
        # Interior point check — origin should be inside the solid
        assert result.val().isInside((0, 0, 0)), \
            "Origin (0,0,0) should be inside the rectangular prism"
    
        # Exterior point check — a point clearly outside the solid should NOT be inside
        # Use a point well beyond the bounding box (2x the half-dimensions away)
        exterior_point = (length, width, height)  # (80, 50, 30) — well outside the box
        assert not result.val().isInside(exterior_point), \
            f"Exterior point {exterior_point} should not be inside the solid"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00003558/gpt_generated.stl')
