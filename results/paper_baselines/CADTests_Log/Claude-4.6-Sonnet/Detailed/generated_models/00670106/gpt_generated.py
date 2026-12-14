import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        diameter = 1.5
        radius = diameter / 2.0   # 0.75
        height = 0.440903
    
        # --- Step 1: Create a cylinder aligned with Z-axis ---
        # Default cylinder in CadQuery has axis along Z
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print(f"[Step 1 - Cylinder Z-axis] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Cylinder Z-axis] Expected: x~{diameter:.5f}, y~{diameter:.5f}, z~{height:.5f}")
        vol = result.val().Volume()
        expected_vol = math.pi * radius**2 * height
        print(f"[Step 1 - Cylinder Z-axis] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        face_count = result.faces().size()
        print(f"[Step 1 - Cylinder Z-axis] Face count: {face_count} (expected 3: top, bottom, curved)")
        print(f"[Step 1 - Cylinder Z-axis] {'PASS' if abs(bb.zlen - height) < 0.001 and abs(bb.xlen - diameter) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Rotate 90° around Y-axis to align cylinder axis with X-axis ---
        # Rotating around Y by 90° maps Z -> X, so the cylinder axis (Z) becomes X
        result = result.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Rotated to X-axis] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 2 - Rotated to X-axis] Expected: x~{height:.5f}, y~{diameter:.5f}, z~{diameter:.5f}")
        vol = result.val().Volume()
        print(f"[Step 2 - Rotated to X-axis] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        face_count = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        print(f"[Step 2 - Rotated to X-axis] Total faces: {face_count}, Cylindrical: {cyl_faces}, Planar: {plane_faces}")
        x_ok = abs(bb.xlen - height) < 0.001
        y_ok = abs(bb.ylen - diameter) < 0.001
        z_ok = abs(bb.zlen - diameter) < 0.001
        print(f"[Step 2 - Rotated to X-axis] x_ok={x_ok}, y_ok={y_ok}, z_ok={z_ok}")
        print(f"[Step 2 - Rotated to X-axis] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: rotation or dimensions wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box checks: X = height (axis), Y = diameter, Z = diameter
        assert abs(bb.xlen - height) < TOL, f"X (height/axis): expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < TOL, f"Y (diameter): expected {diameter}, got {bb.ylen}"
        assert abs(bb.zlen - diameter) < TOL, f"Z (diameter): expected {diameter}, got {bb.zlen}"
    
        # Volume check
        expected_vol = math.pi * radius**2 * height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 3 faces (1 cylindrical curved surface + 2 flat circular ends)
        assert result.faces().size() == 3, \
            f"Face count: expected 3, got {result.faces().size()}"
    
        # Cylindrical face count: 1
        assert result.faces("%Cylinder").size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Planar face count: 2 (the two circular end caps)
        assert result.faces("%Plane").size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Circular edges: 2 (one on each end cap)
        assert result.edges("%Circle").size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Center of mass should be near origin (cylinder was created centered)
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected ~0, got {center.x}"
        assert abs(center.y) < TOL, f"Center Y: expected ~0, got {center.y}"
        assert abs(center.z) < TOL, f"Center Z: expected ~0, got {center.z}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670106/gpt_generated.stl')
