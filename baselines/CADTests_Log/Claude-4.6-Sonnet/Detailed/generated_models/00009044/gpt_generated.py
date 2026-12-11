import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_height = 0.375
        cyl_diameter = 1.5
        cyl_radius = cyl_diameter / 2.0  # 0.75
    
        hole_diameter = 0.237219
        hole_radius = hole_diameter / 2.0  # ~0.118609
    
        # --- Step 1: Create the base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={cyl_diameter:.4f}, y={cyl_diameter:.4f}, z={cyl_height:.4f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, curved side)")
        print(f"[Step 1 - Base Cylinder] BBox PASS: {abs(bb.xlen - cyl_diameter) < 0.01 and abs(bb.ylen - cyl_diameter) < 0.01 and abs(bb.zlen - cyl_height) < 0.01}")
        print(f"[Step 1 - Base Cylinder] Volume PASS: {abs(vol - expected_vol) / expected_vol < 0.01}")
    
        # --- Step 2: Add central circular cutout (through-hole) ---
        result = (
            result
            .faces(">Z").workplane()
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_radius**2 * cyl_height
        expected_vol2 = expected_vol - hole_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Hole] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Hole] Face count: {face_count2} (expected 4: top annulus, bottom annulus, outer cyl, inner cyl)")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected 2: outer + inner)")
        print(f"[Step 2 - Hole] BBox unchanged PASS: {abs(bb2.xlen - cyl_diameter) < 0.01 and abs(bb2.ylen - cyl_diameter) < 0.01 and abs(bb2.zlen - cyl_height) < 0.01}")
        print(f"[Step 2 - Hole] Volume PASS: {abs(vol2 - expected_vol2) / expected_vol2 < 0.01}")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"X extent: expected {cyl_diameter}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Y extent: expected {cyl_diameter}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"Z extent: expected {cyl_height}, got {bb_final.zlen}"
    
        # Volume check
        solid_vol = math.pi * cyl_radius**2 * cyl_height
        hole_vol_final = math.pi * hole_radius**2 * cyl_height
        expected_final_vol = solid_vol - hole_vol_final
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer cylinder, inner cylinder)
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer and inner)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Center of mass should be at (0, 0, 0) due to symmetry
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z}"
    
        # Verify hole exists: a point at center of cylinder should be OUTSIDE the solid
        center_point = (0, 0, 0)
        assert not result.val().isInside(center_point), \
            "Center point should be outside solid (inside the hole)"
    
        # Verify outer body exists: a point at mid-radius should be INSIDE the solid
        mid_radius_point = ((cyl_radius + hole_radius) / 2.0, 0, 0)
        assert result.val().isInside(mid_radius_point), \
            f"Mid-radius point {mid_radius_point} should be inside the solid"
    
        print("\n[Final Verification] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009044/gpt_generated.stl')
