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
        height = 1.23718
        radius = 0.27226
    
        # --- Step 1: Create the cylinder ---
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        expected_xlen = 2 * radius
        expected_ylen = 2 * radius
        expected_zlen = height
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        plane_face_count = result.faces("%Plane").size()
        circ_edge_count = result.edges("%Circle").size()
    
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={expected_xlen:.5f}, y={expected_ylen:.5f}, z={expected_zlen:.5f}")
        print(f"[Step 1 - Cylinder] BBox PASS" if (
            abs(bb.xlen - expected_xlen) < 0.001 and
            abs(bb.ylen - expected_ylen) < 0.001 and
            abs(bb.zlen - expected_zlen) < 0.001
        ) else f"[Step 1 - Cylinder] BBox MISMATCH")
    
        print(f"[Step 1 - Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Cylinder] Volume PASS" if abs(vol - expected_vol) / expected_vol < 0.01
              else f"[Step 1 - Cylinder] Volume MISMATCH")
    
        print(f"[Step 1 - Cylinder] Total faces: {face_count} (expected: 3)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {cyl_face_count} (expected: 1)")
        print(f"[Step 1 - Cylinder] Planar faces: {plane_face_count} (expected: 2)")
        print(f"[Step 1 - Cylinder] Circular edges: {circ_edge_count} (expected: 2)")
        print(f"[Step 1 - Cylinder] Face count PASS" if face_count == 3 else f"[Step 1 - Cylinder] Face count MISMATCH")
        print(f"[Step 1 - Cylinder] Cyl face PASS" if cyl_face_count == 1 else f"[Step 1 - Cylinder] Cyl face MISMATCH")
        print(f"[Step 1 - Cylinder] Plane face PASS" if plane_face_count == 2 else f"[Step 1 - Cylinder] Plane face MISMATCH")
        print(f"[Step 1 - Cylinder] Circ edge PASS" if circ_edge_count == 2 else f"[Step 1 - Cylinder] Circ edge MISMATCH")
    
        # Center of mass check (should be at origin for centered cylinder)
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Cylinder] Center of mass: ({center.x:.5f}, {center.y:.5f}, {center.z:.5f})")
        print(f"[Step 1 - Cylinder] Center PASS" if (
            abs(center.x) < 0.001 and abs(center.y) < 0.001 and abs(center.z) < 0.001
        ) else f"[Step 1 - Cylinder] Center MISMATCH")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2 * radius) < TOL, \
            f"X bounding box: expected {2*radius:.5f}, got {bb.xlen:.5f}"
        assert abs(bb.ylen - 2 * radius) < TOL, \
            f"Y bounding box: expected {2*radius:.5f}, got {bb.ylen:.5f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Z bounding box (height): expected {height:.5f}, got {bb.zlen:.5f}"
    
        # Z extents (centered at origin)
        assert abs(bb.zmin - (-height / 2)) < TOL, \
            f"Z min: expected {-height/2:.5f}, got {bb.zmin:.5f}"
        assert abs(bb.zmax - (height / 2)) < TOL, \
            f"Z max: expected {height/2:.5f}, got {bb.zmax:.5f}"
    
        # Volume check
        expected_vol = math.pi * radius**2 * height
        assert abs(result.val().Volume() - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {result.val().Volume():.6f}"
    
        # Face counts
        assert result.faces().size() == 3, \
            f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Edge counts
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Center of mass at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center of mass X: expected 0, got {center.x:.5f}"
        assert abs(center.y) < TOL, f"Center of mass Y: expected 0, got {center.y:.5f}"
        assert abs(center.z) < TOL, f"Center of mass Z: expected 0, got {center.z:.5f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00003219/gpt_generated.stl')
