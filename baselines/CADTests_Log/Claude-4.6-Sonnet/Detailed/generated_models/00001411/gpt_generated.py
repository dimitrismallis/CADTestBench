import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        radius = 0.014425
        height = 1.5
    
        # --- Step 1: Create the cylinder ---
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        expected_diameter = 2 * radius
        expected_volume = math.pi * radius**2 * height
    
        print(f"[Step 1 - Cylinder] BoundingBox:")
        print(f"  xlen = {bb.xlen:.8f}, expected = {expected_diameter:.8f}")
        print(f"  ylen = {bb.ylen:.8f}, expected = {expected_diameter:.8f}")
        print(f"  zlen = {bb.zlen:.8f}, expected = {height:.8f}")
        print(f"[Step 1 - Cylinder] Volume = {result.val().Volume():.10f}, expected = {expected_volume:.10f}")
        print(f"[Step 1 - Cylinder] Face count = {result.faces().size()} (expected: 3)")
        print(f"[Step 1 - Cylinder] Cylindrical faces = {result.faces('%Cylinder').size()} (expected: 1)")
        print(f"[Step 1 - Cylinder] Circular edges = {result.edges('%Circle').size()} (expected: 2)")
    
        x_ok = abs(bb.xlen - expected_diameter) < 1e-5
        y_ok = abs(bb.ylen - expected_diameter) < 1e-5
        z_ok = abs(bb.zlen - height) < 1e-5
        vol_ok = abs(result.val().Volume() - expected_volume) / expected_volume < 0.001
        face_ok = result.faces().size() == 3
        cyl_ok = result.faces('%Cylinder').size() == 1
        edge_ok = result.edges('%Circle').size() == 2
    
        print(f"[Step 1 - Cylinder] xlen check: {'PASS' if x_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] ylen check: {'PASS' if y_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] zlen check: {'PASS' if z_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] volume check: {'PASS' if vol_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] face count check: {'PASS' if face_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] cylindrical face check: {'PASS' if cyl_ok else 'MISMATCH'}")
        print(f"[Step 1 - Cylinder] circular edge check: {'PASS' if edge_ok else 'MISMATCH'}")
    
        # --- Step 2: Verify center of mass is at origin (cylinder is centered) ---
        center = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Center of Mass] cx={center.x:.8f}, cy={center.y:.8f}, cz={center.z:.8f}")
        print(f"[Step 2 - Center of Mass] Expected: (0, 0, 0)")
        cx_ok = abs(center.x) < 1e-5
        cy_ok = abs(center.y) < 1e-5
        cz_ok = abs(center.z) < 1e-5
        print(f"[Step 2 - Center of Mass] {'PASS' if cx_ok and cy_ok and cz_ok else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-5
        bb = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - expected_diameter) < TOL, \
            f"X diameter: expected {expected_diameter:.8f}, got {bb.xlen:.8f}"
        assert abs(bb.ylen - expected_diameter) < TOL, \
            f"Y diameter: expected {expected_diameter:.8f}, got {bb.ylen:.8f}"
        assert abs(bb.zlen - height) < TOL, \
            f"Height (Z): expected {height:.8f}, got {bb.zlen:.8f}"
    
        # Symmetry: bounding box centered at origin
        assert abs(bb.xmin + bb.xmax) < TOL, \
            f"X not centered: xmin={bb.xmin:.8f}, xmax={bb.xmax:.8f}"
        assert abs(bb.ymin + bb.ymax) < TOL, \
            f"Y not centered: ymin={bb.ymin:.8f}, ymax={bb.ymax:.8f}"
        assert abs(bb.zmin + bb.zmax) < TOL, \
            f"Z not centered: zmin={bb.zmin:.8f}, zmax={bb.zmax:.8f}"
    
        # Volume check (within 0.1% tolerance)
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_volume) / expected_volume < 0.001, \
            f"Volume: expected {expected_volume:.10f}, got {actual_vol:.10f}"
    
        # Face count: 3 faces (top, bottom, curved side)
        assert result.faces().size() == 3, \
            f"Face count: expected 3, got {result.faces().size()}"
    
        # Exactly 1 cylindrical face (the curved side)
        assert result.faces('%Cylinder').size() == 1, \
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Exactly 2 planar faces (top and bottom)
        assert result.faces('%Plane').size() == 2, \
            f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Exactly 2 circular edges (top and bottom rims)
        assert result.edges('%Circle').size() == 2, \
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
    
        # Center of mass at origin
        center = cq.Shape.centerOfMass(result.val())
        assert abs(center.x) < TOL, f"Center X: expected 0, got {center.x:.8f}"
        assert abs(center.y) < TOL, f"Center Y: expected 0, got {center.y:.8f}"
        assert abs(center.z) < TOL, f"Center Z: expected 0, got {center.z:.8f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00001411/gpt_generated.stl')
