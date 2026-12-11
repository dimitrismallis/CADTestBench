import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create rectangular prism 0.3 x 0.7 x 0.3 ---
        result = cq.Workplane("XY").box(0.3, 0.7, 0.3)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        edge_count = result.edges().size()
        vertex_count = result.vertices().size()
    
        expected_xlen = 0.3
        expected_ylen = 0.7
        expected_zlen = 0.3
        expected_vol  = 0.3 * 0.7 * 0.3  # = 0.063
    
        print(f"[Step 1 - Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Box] Expected:    x={expected_xlen}, y={expected_ylen}, z={expected_zlen}")
        print(f"[Step 1 - Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Box] Edges: {edge_count} (expected: 12 for a box)")
        print(f"[Step 1 - Box] Vertices: {vertex_count} (expected: 8 for a box)")
    
        x_ok  = abs(bb.xlen - expected_xlen) < 1e-4
        y_ok  = abs(bb.ylen - expected_ylen) < 1e-4
        z_ok  = abs(bb.zlen - expected_zlen) < 1e-4
        vol_ok = abs(vol - expected_vol) < 1e-6
        face_ok = face_count == 6
    
        print(f"[Step 1 - Box] X dim:   {'PASS' if x_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Box] Y dim:   {'PASS' if y_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Box] Z dim:   {'PASS' if z_ok  else 'MISMATCH'}")
        print(f"[Step 1 - Box] Volume:  {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Box] Faces:   {'PASS' if face_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box dimensions
        assert abs(bb.xlen - 0.3) < TOL, \
            f"X length: expected 0.3, got {bb.xlen:.6f}"
        assert abs(bb.ylen - 0.7) < TOL, \
            f"Y width: expected 0.7, got {bb.ylen:.6f}"
        assert abs(bb.zlen - 0.3) < TOL, \
            f"Z height: expected 0.3, got {bb.zlen:.6f}"
    
        # Volume
        expected_volume = 0.3 * 0.7 * 0.3
        assert abs(vol - expected_volume) < 1e-6, \
            f"Volume: expected {expected_volume:.6f}, got {vol:.6f}"
    
        # Topology: a simple box has 6 faces, 12 edges, 8 vertices
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
        assert edge_count == 12, \
            f"Edge count: expected 12, got {edge_count}"
        assert vertex_count == 8, \
            f"Vertex count: expected 8, got {vertex_count}"
    
        # All faces are planar (no curved surfaces)
        planar_face_count = result.faces("%Plane").size()
        assert planar_face_count == 6, \
            f"Planar face count: expected 6, got {planar_face_count}"
    
        # Centered at origin: bounding box should be symmetric about (0,0,0)
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"Box not centered in X: xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}"
        assert abs(bb.ymin + bb.ymax) < TOL, \
            f"Box not centered in Y: ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}"
        assert abs(bb.zmin + bb.zmax) < TOL, \
            f"Box not centered in Z: zmin={bb.zmin:.4f}, zmax={bb.zmax:.4f}"
    
        # Center of mass should be at origin
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.6f}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z:.6f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00003247/gpt_generated.stl')
