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
        cyl_height = 0.48649
        cyl_radius = 0.75
        cyl_diameter = cyl_radius * 2  # 1.5
        hole_diameter = 0.243243243243244
        hole_radius = hole_diameter / 2  # ~0.121621621621622
    
        # --- Step 1: Create the base cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={cyl_diameter:.5f}, y={cyl_diameter:.5f}, z={cyl_height:.5f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected: 3 — top, bottom, curved side)")
        print(f"[Step 1 - Base Cylinder] BBox X PASS" if abs(bb.xlen - cyl_diameter) < 0.001 else f"[Step 1 - Base Cylinder] BBox X MISMATCH: got {bb.xlen:.5f}, expected {cyl_diameter:.5f}")
        print(f"[Step 1 - Base Cylinder] BBox Y PASS" if abs(bb.ylen - cyl_diameter) < 0.001 else f"[Step 1 - Base Cylinder] BBox Y MISMATCH: got {bb.ylen:.5f}, expected {cyl_diameter:.5f}")
        print(f"[Step 1 - Base Cylinder] BBox Z PASS" if abs(bb.zlen - cyl_height) < 0.001 else f"[Step 1 - Base Cylinder] BBox Z MISMATCH: got {bb.zlen:.5f}, expected {cyl_height:.5f}")
        print(f"[Step 1 - Base Cylinder] Volume PASS" if abs(vol - expected_vol) / expected_vol < 0.01 else f"[Step 1 - Base Cylinder] Volume MISMATCH: got {vol:.6f}, expected {expected_vol:.6f}")
        print(f"[Step 1 - Base Cylinder] Face count PASS" if face_count == 3 else f"[Step 1 - Base Cylinder] Face count MISMATCH: got {face_count}, expected 3")
    
        # --- Step 2: Add central through-hole ---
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
        print(f"\n[Step 2 - Through Hole] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Through Hole] Expected BBox: x={cyl_diameter:.5f}, y={cyl_diameter:.5f}, z={cyl_height:.5f}")
        print(f"[Step 2 - Through Hole] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Through Hole] Total face count: {face_count2} (expected: 4 — top annulus, bottom annulus, outer cylinder, inner cylinder)")
        print(f"[Step 2 - Through Hole] Cylindrical faces: {cyl_faces} (expected: 2 — outer and inner)")
        print(f"[Step 2 - Through Hole] BBox X PASS" if abs(bb2.xlen - cyl_diameter) < 0.001 else f"[Step 2 - Through Hole] BBox X MISMATCH: got {bb2.xlen:.5f}, expected {cyl_diameter:.5f}")
        print(f"[Step 2 - Through Hole] BBox Y PASS" if abs(bb2.ylen - cyl_diameter) < 0.001 else f"[Step 2 - Through Hole] BBox Y MISMATCH: got {bb2.ylen:.5f}, expected {cyl_diameter:.5f}")
        print(f"[Step 2 - Through Hole] BBox Z PASS" if abs(bb2.zlen - cyl_height) < 0.001 else f"[Step 2 - Through Hole] BBox Z MISMATCH: got {bb2.zlen:.5f}, expected {cyl_height:.5f}")
        print(f"[Step 2 - Through Hole] Volume PASS" if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else f"[Step 2 - Through Hole] Volume MISMATCH: got {vol2:.6f}, expected {expected_vol2:.6f}")
        print(f"[Step 2 - Through Hole] Face count PASS" if face_count2 == 4 else f"[Step 2 - Through Hole] Face count MISMATCH: got {face_count2}, expected 4")
        print(f"[Step 2 - Through Hole] Cylindrical faces PASS" if cyl_faces == 2 else f"[Step 2 - Through Hole] Cylindrical faces MISMATCH: got {cyl_faces}, expected 2")
    
        # --- Final object verification ---
        TOL = 0.001
        TOL_VOL = 0.01  # 1% tolerance
    
        bb_final = result.val().BoundingBox()
        vol_final = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"Final BBox X: expected {cyl_diameter:.5f}, got {bb_final.xlen:.5f}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"Final BBox Y: expected {cyl_diameter:.5f}, got {bb_final.ylen:.5f}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"Final BBox Z: expected {cyl_height:.5f}, got {bb_final.zlen:.5f}"
    
        # Volume check: cylinder minus hole
        expected_final_vol = math.pi * cyl_radius**2 * cyl_height - math.pi * hole_radius**2 * cyl_height
        assert abs(vol_final - expected_final_vol) / expected_final_vol < TOL_VOL, \
            f"Final Volume: expected ~{expected_final_vol:.6f}, got {vol_final:.6f}"
    
        # Face count: 4 faces (top annulus, bottom annulus, outer cylinder wall, inner cylinder wall)
        assert result.faces().size() == 4, \
            f"Final face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer wall + inner hole wall)
        assert result.faces("%Cylinder").size() == 2, \
            f"Final cylindrical face count: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Planar faces: 2 (top and bottom annuli)
        assert result.faces("%Plane").size() == 2, \
            f"Final planar face count: expected 2, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at (0, 0, 0) due to symmetry (cylinder centered at origin)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x:.6f}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y:.6f}"
        assert abs(com.z) < TOL, f"Center of mass Z: expected 0, got {com.z:.6f}"
    
        # Verify hole exists: a point at the center axis inside the hole should NOT be inside the solid
        # Check at mid-height, at a radius smaller than hole_radius
        test_point_inside_hole = (0.0, 0.0, 0.0)  # center of cylinder at mid-height (z=0 since centered)
        assert not result.val().isInside(test_point_inside_hole), \
            f"Center point should be OUTSIDE solid (inside hole), but isInside returned True"
    
        # A point at mid-radius between hole and outer wall should be inside the solid
        mid_radius = (hole_radius + cyl_radius) / 2
        test_point_in_solid = (mid_radius, 0.0, 0.0)
        assert result.val().isInside(test_point_in_solid), \
            f"Mid-radius point ({mid_radius:.4f}, 0, 0) should be INSIDE solid, but isInside returned False"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00001490/gpt_generated.stl')
