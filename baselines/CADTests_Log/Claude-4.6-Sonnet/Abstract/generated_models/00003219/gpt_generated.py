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
        height = 100.0    # mm  (long cylinder)
    
        # --- Step 1: Create the long cylinder ---
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        face_count = result.faces().size()
        cyl_face_count = result.faces("%Cylinder").size()
        planar_face_count = result.faces("%Plane").size()
    
        print(f"[Step 1 - Long Cylinder] BoundingBox:")
        print(f"  xlen={bb.xlen:.4f}  (expected {2*radius:.4f})")
        print(f"  ylen={bb.ylen:.4f}  (expected {2*radius:.4f})")
        print(f"  zlen={bb.zlen:.4f}  (expected {height:.4f})")
        print(f"[Step 1 - Long Cylinder] Volume: {vol:.4f}  (expected {expected_vol:.4f})")
        print(f"[Step 1 - Long Cylinder] Total faces: {face_count}  (expected 3: 1 curved + 2 flat caps)")
        print(f"[Step 1 - Long Cylinder] Cylindrical faces: {cyl_face_count}  (expected 1)")
        print(f"[Step 1 - Long Cylinder] Planar faces: {planar_face_count}  (expected 2)")
        print(f"[Step 1 - Long Cylinder] BBox X: {'PASS' if abs(bb.xlen - 2*radius) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] BBox Y: {'PASS' if abs(bb.ylen - 2*radius) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] BBox Z: {'PASS' if abs(bb.zlen - height) < 0.01 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Volume: {'PASS' if abs(vol - expected_vol) / expected_vol < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Face count: {'PASS' if face_count == 3 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Cylindrical faces: {'PASS' if cyl_face_count == 1 else 'MISMATCH'}")
        print(f"[Step 1 - Long Cylinder] Planar faces: {'PASS' if planar_face_count == 2 else 'MISMATCH'}")
    
        # Check center of mass is at origin (cylinder is centered)
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 1 - Long Cylinder] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})  (expected ~0, 0, 0)")
        print(f"[Step 1 - Long Cylinder] Center: {'PASS' if abs(center.x) < 0.01 and abs(center.y) < 0.01 and abs(center.z) < 0.01 else 'MISMATCH'}")
    
        # Check circular edges (top and bottom circles)
        circ_edge_count = result.edges("%Circle").size()
        print(f"[Step 1 - Long Cylinder] Circular edges: {circ_edge_count}  (expected 2)")
        print(f"[Step 1 - Long Cylinder] Circular edges: {'PASS' if circ_edge_count == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
    
        # Bounding box checks
        assert abs(bb.xlen - 2*radius) < TOL, \
            f"BBox X: expected {2*radius}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - 2*radius) < TOL, \
            f"BBox Y: expected {2*radius}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - height) < TOL, \
            f"BBox Z: expected {height}, got {bb.zlen:.4f}"
    
        # Volume check (within 0.1%)
        assert abs(vol - expected_vol) / expected_vol < 0.001, \
            f"Volume: expected {expected_vol:.4f}, got {vol:.4f}"
    
        # Face counts
        assert result.faces().size() == 3, \
            f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edge count
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Center of mass at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.4f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.4f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.4f}"
    
        # Aspect ratio: height >> diameter (long cylinder)
        assert height / (2*radius) >= 5, \
            f"Aspect ratio (height/diameter): expected >= 5, got {height/(2*radius):.2f}"
    
        # Top face at +Z = height/2, bottom face at -Z = -height/2
        assert abs(bb.zmax - height/2) < TOL, \
            f"Top Z: expected {height/2}, got {bb.zmax:.4f}"
        assert abs(bb.zmin + height/2) < TOL, \
            f"Bottom Z: expected {-height/2}, got {bb.zmin:.4f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00003219/gpt_generated.stl')
