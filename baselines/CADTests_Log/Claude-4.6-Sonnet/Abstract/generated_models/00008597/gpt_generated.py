import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        side   = 20.0   # square side length (mm)
        height = 20.0   # extrusion height (mm)
    
        # --- Step 1: Draw a square on the XY plane ---
        result = cq.Workplane("XY").rect(side, side)
    
        # --- Debug: Step 1 ---
        # A pending wire (2D sketch) has no volume; inspect the wire count
        wire_count = result.wires().size()
        print(f"[Step 1 - Square sketch] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Square sketch] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 wire'}")
    
        # --- Step 2: Extrude the square to create a 3D solid ---
        result = result.extrude(height)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = side * side * height
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 2 - Extrude] Expected:    x={side:.2f},  y={side:.2f},  z={height:.2f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.4f} (expected: {expected_vol:.4f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a box)")
        print(f"[Step 2 - Extrude] BBox X {'PASS' if abs(bb.xlen - side)   < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Y {'PASS' if abs(bb.ylen - side)   < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BBox Z {'PASS' if abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces  {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - side)   < TOL, f"X length: expected {side}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - side)   < TOL, f"Y length: expected {side}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen:.4f}"
    
        # Bounding box centred at origin in X/Y, and at height/2 in Z
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z - height / 2) < TOL, f"Center Z: expected {height/2}, got {center.z:.4f}"
    
        # Volume
        expected_vol = side * side * height
        assert abs(result.val().Volume() - expected_vol) < TOL, \
            f"Volume: expected {expected_vol}, got {result.val().Volume():.4f}"
    
        # Face count: a box has exactly 6 planar faces
        assert result.faces().size() == 6, \
            f"Face count: expected 6, got {result.faces().size()}"
    
        # All faces must be planar (no cylinders, spheres, etc.)
        assert result.faces("%Plane").size() == 6, \
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # Top face at z = height, bottom face at z = 0
        top_z    = result.faces(">Z").val().CenterOfBoundBox().z
        bottom_z = result.faces("<Z").val().CenterOfBoundBox().z
        assert abs(top_z    - height) < TOL, f"Top face Z: expected {height}, got {top_z:.4f}"
        assert abs(bottom_z - 0.0)   < TOL, f"Bottom face Z: expected 0, got {bottom_z:.4f}"
    
        # Edge count: a box has exactly 12 edges
        assert result.edges().size() == 12, \
            f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: a box has exactly 8 vertices
        assert result.vertices().size() == 8, \
            f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Confirm the solid is a single solid
        assert result.solids().size() == 1, \
            f"Solid count: expected 1, got {result.solids().size()}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00008597/gpt_generated.stl')
