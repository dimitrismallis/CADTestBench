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
        cyl1_diameter = 0.38527
        cyl1_radius   = cyl1_diameter / 2.0   # 0.192635
        cyl1_height   = 0.256849
    
        cyl2_diameter = 0.256849
        cyl2_radius   = cyl2_diameter / 2.0   # 0.1284245
        cyl2_height   = 0.493151
    
        # --- Step 1: First cylinder centered at origin ---
        # Cylinder 1: centered at (0,0,0), extends from z=-cyl1_height/2 to z=+cyl1_height/2
        cyl1 = cq.Workplane("XY").cylinder(cyl1_height, cyl1_radius)
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * cyl1_radius**2 * cyl1_height
        print(f"[Step 1 - Cyl1] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Cyl1] Expected:    x={cyl1_diameter:.6f}, y={cyl1_diameter:.6f}, z={cyl1_height:.6f}")
        print(f"[Step 1 - Cyl1] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Cyl1] Faces: {cyl1.faces().size()} (expected 3: top, bottom, side)")
        print(f"[Step 1 - Cyl1] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f}")
        print(f"[Step 1 - Cyl1] {'PASS' if abs(bb1.xlen - cyl1_diameter) < 0.001 and abs(bb1.zlen - cyl1_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Second cylinder connected to center of first cylinder's base ---
        # The base of cyl1 is at z = -cyl1_height/2
        # The second cylinder extends downward from there
        # We place cyl2 centered at z = -cyl1_height/2 - cyl2_height/2
        cyl2_center_z = -cyl1_height / 2.0 - cyl2_height / 2.0
    
        cyl2 = cq.Workplane("XY").workplane(offset=cyl2_center_z).cylinder(cyl2_height, cyl2_radius)
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        vol2 = cyl2.val().Volume()
        expected_vol2 = math.pi * cyl2_radius**2 * cyl2_height
        print(f"[Step 2 - Cyl2] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cyl2] Expected:    x={cyl2_diameter:.6f}, y={cyl2_diameter:.6f}, z={cyl2_height:.6f}")
        print(f"[Step 2 - Cyl2] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Cyl2] Faces: {cyl2.faces().size()} (expected 3: top, bottom, side)")
        print(f"[Step 2 - Cyl2] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        expected_zmin = -cyl1_height / 2.0 - cyl2_height
        expected_zmax = -cyl1_height / 2.0
        print(f"[Step 2 - Cyl2] Expected zmin={expected_zmin:.6f}, zmax={expected_zmax:.6f}")
        print(f"[Step 2 - Cyl2] {'PASS' if abs(bb2.xlen - cyl2_diameter) < 0.001 and abs(bb2.zlen - cyl2_height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union both cylinders ---
        result = cyl1.union(cyl2)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol_total = expected_vol1 + expected_vol2  # no overlap since cyl2 is smaller and below
        print(f"[Step 3 - Union] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        expected_total_z = cyl1_height / 2.0 + cyl2_height + cyl1_height / 2.0
        # total z span = cyl1_height + cyl2_height
        expected_total_z = cyl1_height + cyl2_height
        print(f"[Step 3 - Union] Expected z span: {expected_total_z:.6f}")
        print(f"[Step 3 - Union] Volume: {vol:.6f}, Expected: {expected_vol_total:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 3 - Union] Expected zmin={-cyl1_height/2.0 - cyl2_height:.6f}, zmax={cyl1_height/2.0:.6f}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb.zlen - expected_total_z) < 0.001 else 'MISMATCH: z span wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_final.xlen - cyl1_diameter) < TOL, \
            f"X span: expected {cyl1_diameter:.6f}, got {bb_final.xlen:.6f}"
        assert abs(bb_final.ylen - cyl1_diameter) < TOL, \
            f"Y span: expected {cyl1_diameter:.6f}, got {bb_final.ylen:.6f}"
    
        expected_zspan = cyl1_height + cyl2_height
        assert abs(bb_final.zlen - expected_zspan) < TOL, \
            f"Z span: expected {expected_zspan:.6f}, got {bb_final.zlen:.6f}"
    
        # Z extents
        expected_zmax = cyl1_height / 2.0
        expected_zmin = -cyl1_height / 2.0 - cyl2_height
        assert abs(bb_final.zmax - expected_zmax) < TOL, \
            f"zmax: expected {expected_zmax:.6f}, got {bb_final.zmax:.6f}"
        assert abs(bb_final.zmin - expected_zmin) < TOL, \
            f"zmin: expected {expected_zmin:.6f}, got {bb_final.zmin:.6f}"
    
        # Volume check: sum of both cylinders (no overlap)
        expected_vol = math.pi * cyl1_radius**2 * cyl1_height + math.pi * cyl2_radius**2 * cyl2_height
        assert abs(vol_final - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {vol_final:.6f}"
    
        # Cylindrical faces: 2 cylinders = 2 curved faces + 3 flat faces (top of cyl1, bottom of cyl2, annular ring at junction)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, \
            f"Cylindrical faces: expected 2, got {cyl_faces}"
    
        # Planar faces: top of cyl1 (1) + annular ring at junction (1) + bottom of cyl2 (1) = 3
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 3, \
            f"Planar faces: expected 3, got {planar_faces}"
    
        # Cyl2 is smaller diameter than cyl1, so cyl2 is fully inside cyl1's footprint
        # Check that cyl2 radius < cyl1 radius
        assert cyl2_radius < cyl1_radius, \
            f"Cyl2 should be smaller: cyl2_r={cyl2_radius:.6f}, cyl1_r={cyl1_radius:.6f}"
    
        # Check a point inside cyl1 (top region)
        pt_in_cyl1 = (0.0, 0.0, cyl1_height / 4.0)
        assert result.val().isInside(pt_in_cyl1), \
            f"Point {pt_in_cyl1} should be inside cyl1 region"
    
        # Check a point inside cyl2 (bottom region)
        pt_in_cyl2 = (0.0, 0.0, -cyl1_height / 2.0 - cyl2_height / 2.0)
        assert result.val().isInside(pt_in_cyl2), \
            f"Point {pt_in_cyl2} should be inside cyl2 region"
    
        # Check a point outside (beyond cyl1 radius in cyl1 region)
        pt_outside = (cyl1_radius + 0.05, 0.0, 0.0)
        assert not result.val().isInside(pt_outside), \
            f"Point {pt_outside} should be outside the solid"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00005161/gpt_generated.stl')
