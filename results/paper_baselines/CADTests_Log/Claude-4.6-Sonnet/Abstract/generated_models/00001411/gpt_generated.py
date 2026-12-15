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
        radius = 5.0      # mm
        height = 500.0    # mm — "very long"
    
        # --- Step 1: Create the long cylinder ---
        result = cq.Workplane("XY").cylinder(height=height, radius=radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        planar_face_count = result.faces("%Plane").size()
    
        print(f"[Step 1 - Long Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Long Cylinder] Expected BBox: x={2*radius:.4f}, y={2*radius:.4f}, z={height:.4f}")
        print(f"[Step 1 - Long Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Long Cylinder] Total faces: {face_count} (expected: 3 — 1 curved + 2 flat caps)")
        print(f"[Step 1 - Long Cylinder] Cylindrical faces: {cyl_face_count} (expected: 1)")
        print(f"[Step 1 - Long Cylinder] Planar faces: {planar_face_count} (expected: 2)")
        print(f"[Step 1 - Long Cylinder] BBox X {'PASS' if abs(bb.xlen - 2*radius) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] BBox Y {'PASS' if abs(bb.ylen - 2*radius) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] BBox Z {'PASS' if abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Face count {'PASS' if face_count == 3 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2 * radius) < TOL, \
            f"BBox X: expected {2*radius}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2 * radius) < TOL, \
            f"BBox Y: expected {2*radius}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb.zlen:.4f}"
    
        # Cylinder is centered at origin — zmin and zmax should be symmetric
        assert abs(bb.zmin - (-height / 2)) < TOL, \
            f"BBox zmin: expected {-height/2}, got {bb.zmin:.4f}"
        assert abs(bb.zmax - (height / 2)) < TOL, \
            f"BBox zmax: expected {height/2}, got {bb.zmax:.4f}"
    
        # Volume check
        expected_vol = math.pi * radius**2 * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.4f}, got {actual_vol:.4f}"
    
        # Face count: 1 cylindrical + 2 flat caps = 3 total
        assert result.faces().size() == 3, \
            f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Edge count: 2 circular edges (top and bottom rims)
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Center of mass should be at origin (0, 0, 0) for a centered cylinder
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected 0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected 0, got {com.y:.4f}"
        assert abs(com.z) < TOL, f"CoM Z: expected 0, got {com.z:.4f}"
    
        # Confirm a point on the axis is inside the solid
        assert result.val().isInside((0, 0, 0)), "Origin should be inside the cylinder"
        assert result.val().isInside((0, 0, 200)), "Point at z=200 should be inside the cylinder"
        assert result.val().isInside((0, 0, -200)), "Point at z=-200 should be inside the cylinder"
    
        # Confirm a point outside the radius is NOT inside
        assert not result.val().isInside((10, 0, 0)), "Point at x=10 should be outside the cylinder"
    
        print("\n[Final Verification] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00001411/gpt_generated.stl')
