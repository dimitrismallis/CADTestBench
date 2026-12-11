import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create a 1.5 x 1.5 square profile on the XY plane ---
        result = cq.Workplane("XY").rect(1.5, 1.5)
    
        # --- Debug: Step 1 ---
        wire_count = result.size()
        print(f"[Step 1 - Square Profile] Items on stack: {wire_count} (expected: 1 wire)")
        print(f"[Step 1 - Square Profile] {'PASS' if wire_count == 1 else 'MISMATCH: expected 1 item on stack'}")
    
        # --- Step 2: Extrude the square profile to height 0.75 ---
        result = result.extrude(0.75)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 1.5 * 1.5 * 0.75
        face_count = result.faces().size()
    
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 2 - Extrude] Expected BoundingBox: x=1.5, y=1.5, z=0.75")
        print(f"[Step 2 - Extrude] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 2 - Extrude] Face count: {face_count} (expected: 6 for a box)")
        print(f"[Step 2 - Extrude] BoundingBox X: {'PASS' if abs(bb.xlen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BoundingBox Y: {'PASS' if abs(bb.ylen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] BoundingBox Z: {'PASS' if abs(bb.zlen - 0.75) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Volume: {'PASS' if abs(vol - expected_vol) < 0.0001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Debug: Additional geometry checks ---
        planar_faces = result.faces("%Plane").size()
        top_face_zmax = result.faces(">Z").val().BoundingBox().zmax
        bottom_face_zmin = result.faces("<Z").val().BoundingBox().zmin
    
        # Extrude from XY plane (Z=0) upward → zmin=0, zmax=0.75
        print(f"[Step 2 - Extrude] Planar faces: {planar_faces} (expected: 6)")
        print(f"[Step 2 - Extrude] Top face Z max: {top_face_zmax:.4f} (expected: 0.75)")
        print(f"[Step 2 - Extrude] Bottom face Z min: {bottom_face_zmin:.4f} (expected: 0.0)")
        print(f"[Step 2 - Extrude] Planar faces: {'PASS' if planar_faces == 6 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Top Z: {'PASS' if abs(top_face_zmax - 0.75) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Bottom Z: {'PASS' if abs(bottom_face_zmin - 0.0) < 0.001 else 'MISMATCH'}")
    
        # Center of mass: X=0, Y=0 (rect is centered), Z=0.375 (midpoint of 0 to 0.75)
        center = cq.Shape.centerOfMass(result.val())
        print(f"[Step 2 - Extrude] Center of mass: ({center.x:.4f}, {center.y:.4f}, {center.z:.4f})")
        print(f"[Step 2 - Extrude] Center of mass X: {'PASS' if abs(center.x) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Center of mass Y: {'PASS' if abs(center.y) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] Center of mass Z: {'PASS' if abs(center.z - 0.375) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box dimensions
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - 1.5) < TOL, f"X dimension: expected 1.5, got {bb.xlen}"
        assert abs(bb.ylen - 1.5) < TOL, f"Y dimension: expected 1.5, got {bb.ylen}"
        assert abs(bb.zlen - 0.75) < TOL, f"Z dimension: expected 0.75, got {bb.zlen}"
    
        # Volume
        expected_vol = 1.5 * 1.5 * 0.75
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) < TOL, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Face counts
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
    
        # No cylindrical faces (pure box)
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Edge count: a box has 12 edges
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
    
        # Vertex count: a box has 8 vertices
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Bounding box extents:
        # rect(1.5, 1.5) is centered at XY origin → xmin=-0.75, xmax=0.75, ymin=-0.75, ymax=0.75
        # extrude(0.75) goes from Z=0 upward → zmin=0.0, zmax=0.75
        assert abs(bb.xmin - (-0.75)) < TOL, f"X min: expected -0.75, got {bb.xmin}"
        assert abs(bb.xmax - 0.75) < TOL, f"X max: expected 0.75, got {bb.xmax}"
        assert abs(bb.ymin - (-0.75)) < TOL, f"Y min: expected -0.75, got {bb.ymin}"
        assert abs(bb.ymax - 0.75) < TOL, f"Y max: expected 0.75, got {bb.ymax}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - 0.75) < TOL, f"Z max: expected 0.75, got {bb.zmax}"
    
        # Center of mass: (0, 0, 0.375)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center of mass X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center of mass Y: expected 0, got {center.y}"
        assert abs(center.z - 0.375) < TOL, f"Center of mass Z: expected 0.375, got {center.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00008597/gpt_generated.stl')
