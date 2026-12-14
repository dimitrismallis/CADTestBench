import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        diameter = 100.0   # very large diameter
        radius   = diameter / 2.0  # 50mm
        height   = 20.0    # short height (height/diameter = 0.2)
    
        # --- Step 1: Create the short cylinder with large diameter ---
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        print(f"[Step 1 - Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Cylinder] Expected BBox: x={diameter:.2f}, y={diameter:.2f}, z={height:.2f}")
        print(f"[Step 1 - Cylinder] Volume: {vol:.4f}")
        print(f"[Step 1 - Cylinder] Expected Volume: {expected_vol:.4f}")
        print(f"[Step 1 - Cylinder] Volume match: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] Total faces: {face_count} (expected 3)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Cylinder] Planar faces: {plane_faces} (expected 2)")
        print(f"[Step 1 - Cylinder] Face count: {'PASS' if face_count == 3 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] BBox X: {'PASS' if abs(bb.xlen - diameter) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] BBox Y: {'PASS' if abs(bb.ylen - diameter) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.1 else 'MISMATCH'}")
    
        # Center of mass check (should be at origin for a centered cylinder)
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Cylinder] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 1 - Cylinder] Center at origin: {'PASS' if abs(center.x) < 0.1 and abs(center.y) < 0.1 and abs(center.z) < 0.1 else 'MISMATCH'}")
    
        # Diameter >> height check
        print(f"[Step 1 - Cylinder] Diameter/Height ratio: {diameter/height:.2f} (expected >> 1, i.e. short & wide)")
        print(f"[Step 1 - Cylinder] Short & wide: {'PASS' if diameter / height >= 4 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
    
        # Bounding box
        assert abs(bb.xlen - diameter) < TOL, \
            f"BBox X: expected {diameter}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - diameter) < TOL, \
            f"BBox Y: expected {diameter}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb.zlen:.4f}"
    
        # Volume
        expected_vol = math.pi * radius**2 * height
        actual_vol   = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f}"
    
        # Face counts
        assert result.faces().size() == 3, \
            f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edges (top and bottom circles)
        circ_edges = result.edges("%Circle").size()
        assert circ_edges == 2, \
            f"Circular edges: expected 2, got {circ_edges}"
    
        # Center of mass at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"CoM X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"CoM Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"CoM Z: expected 0, got {center.z:.4f}"
    
        # Diameter is much larger than height (short & wide)
        assert diameter / height >= 4, \
            f"Diameter/Height ratio: expected >= 4, got {diameter/height:.2f}"
    
        # The cylinder is wide: top face area should equal pi*r^2
        top_face_area = result.faces(">Z").val().Area()
        expected_face_area = math.pi * radius**2
        assert abs(top_face_area - expected_face_area) / expected_face_area < 0.01, \
            f"Top face area: expected ~{expected_face_area:.2f}, got {top_face_area:.2f}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00670106/gpt_generated.stl')
