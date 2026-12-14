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
        cyl_height   = 20.0    # short height
        cyl_diameter = 200.0   # very large diameter
        cyl_radius   = cyl_diameter / 2.0  # 100mm
    
        hole_diameter = 20.0   # small central cutout
        hole_radius   = hole_diameter / 2.0  # 10mm
    
        # --- Step 1: Create the large short cylinder ---
        result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = math.pi * cyl_radius**2 * cyl_height
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base Cylinder] Expected BBox: x={cyl_diameter:.2f}, y={cyl_diameter:.2f}, z={cyl_height:.2f}")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.4f}, Expected: {expected_vol:.4f}")
        print(f"[Step 1 - Base Cylinder] Face count: {face_count} (expected 3: top, bottom, curved side)")
        print(f"[Step 1 - Base Cylinder] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 1 - Base Cylinder] BBox X {'PASS' if abs(bb.xlen - cyl_diameter) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] BBox Y {'PASS' if abs(bb.ylen - cyl_diameter) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] BBox Z {'PASS' if abs(bb.zlen - cyl_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 1 - Base Cylinder] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Step 2: Add small circular cutout at the center ---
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
        cyl_faces2  = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Central Hole] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Central Hole] Volume: {vol2:.4f}, Expected: {expected_vol2:.4f}")
        print(f"[Step 2 - Central Hole] Face count: {face_count2} (expected 4: top, bottom, outer cyl, inner cyl)")
        print(f"[Step 2 - Central Hole] Cylindrical faces: {cyl_faces2} (expected 2: outer + inner hole)")
        print(f"[Step 2 - Central Hole] BBox unchanged {'PASS' if abs(bb2.xlen - cyl_diameter) < 0.1 and abs(bb2.zlen - cyl_height) < 0.1 else 'MISMATCH'}")
        print(f"[Step 2 - Central Hole] Volume {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH'}")
        print(f"[Step 2 - Central Hole] Cylindrical faces {'PASS' if cyl_faces2 == 2 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        VOL_TOL = 0.01  # 1% tolerance
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - cyl_diameter) < TOL, \
            f"BBox X: expected {cyl_diameter}, got {bb_final.xlen:.4f}"
        assert abs(bb_final.ylen - cyl_diameter) < TOL, \
            f"BBox Y: expected {cyl_diameter}, got {bb_final.ylen:.4f}"
        assert abs(bb_final.zlen - cyl_height) < TOL, \
            f"BBox Z: expected {cyl_height}, got {bb_final.zlen:.4f}"
    
        # Volume check: large cylinder minus small hole
        final_vol = result.val().Volume()
        expected_final_vol = math.pi * cyl_radius**2 * cyl_height - math.pi * hole_radius**2 * cyl_height
        assert abs(final_vol - expected_final_vol) / expected_final_vol < VOL_TOL, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {final_vol:.2f}"
    
        # Face count: top annular face, bottom annular face, outer cylindrical face, inner cylindrical face = 4
        assert result.faces().size() == 4, \
            f"Face count: expected 4, got {result.faces().size()}"
    
        # Cylindrical faces: 2 (outer large cylinder + inner small hole)
        assert result.faces("%Cylinder").size() == 2, \
            f"Cylindrical faces: expected 2, got {result.faces('%Cylinder').size()}"
    
        # Diameter ratio check: outer >> inner (large diameter vs small hole)
        assert cyl_diameter / hole_diameter == 10.0, \
            f"Diameter ratio: expected 10.0, got {cyl_diameter / hole_diameter}"
    
        # Center of mass should be at origin (symmetric shape)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"CoM X: expected ~0, got {com.x:.4f}"
        assert abs(com.y) < TOL, f"CoM Y: expected ~0, got {com.y:.4f}"
        assert abs(com.z) < TOL, f"CoM Z: expected ~0, got {com.z:.4f}"
    
        # Verify hole goes all the way through: a point at center inside hole should NOT be inside solid
        center_point = (0.0, 0.0, 0.0)
        assert not result.val().isInside(center_point), \
            "Center point should NOT be inside solid (hole should pass through)"
    
        # Verify a point on the outer body IS inside the solid
        outer_point = (50.0, 0.0, 0.0)  # halfway out on the radius, at mid-height
        assert result.val().isInside(outer_point), \
            f"Point at (50, 0, 0) should be inside the solid body"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009044/gpt_generated.stl')
