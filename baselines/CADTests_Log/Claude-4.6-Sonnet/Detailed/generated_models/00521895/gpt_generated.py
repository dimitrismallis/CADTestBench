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
        length = 1.0
        width  = 0.75
        height = 0.75
        cyl_diameter = 0.5
        cyl_radius   = cyl_diameter / 2.0  # 0.25
    
        # --- Step 1: Create the rectangular prism (box) ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        face_count = result.faces().size()
        print(f"[Step 1 - Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Box] Expected:    x={length}, y={width}, z={height}")
        print(f"[Step 1 - Box] Volume: {vol:.6f} | Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Box] Faces: {face_count} (expected 6 for a plain box)")
        print(f"[Step 1 - Box] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: box dimensions wrong'}")
    
        # --- Step 2: Cut a hollow cylinder through the center ---
        # The cylinder is centered at (0,0) in XY (center of the box), runs full height
        result = (
            result
            .faces(">Z").workplane()
            .circle(cyl_radius)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cyl_vol = math.pi * (cyl_radius ** 2) * height
        expected_vol2 = expected_vol - cyl_vol
        face_count2 = result.faces().size()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"\n[Step 2 - Hollow Cylinder Cut] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Hollow Cylinder Cut] Volume: {vol2:.6f} | Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Hollow Cylinder Cut] Total faces: {face_count2} (expected 7: 6 box faces + 1 cylindrical)")
        print(f"[Step 2 - Hollow Cylinder Cut] Cylindrical faces: {cyl_faces} (expected 1)")
        print(f"[Step 2 - Hollow Cylinder Cut] Volume check: {'PASS' if abs(vol2 - expected_vol2) < 0.001 else 'MISMATCH: volume wrong'}")
        print(f"[Step 2 - Hollow Cylinder Cut] Cyl face check: {'PASS' if cyl_faces == 1 else 'MISMATCH: cylindrical face count wrong'}")
    
        # --- Debug: Center of mass check ---
        com = cq.Shape.centerOfMass(result.val())
        print(f"\n[Step 2 - Center of Mass] CoM: x={com.x:.4f}, y={com.y:.4f}, z={com.z:.4f}")
        print(f"[Step 2 - Center of Mass] Expected: x=0, y=0, z=0 (symmetric about origin)")
        print(f"[Step 2 - Center of Mass] {'PASS' if abs(com.x) < 0.001 and abs(com.y) < 0.001 and abs(com.z) < 0.001 else 'MISMATCH: center of mass off'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - length) < TOL, f"X length: expected {length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - width)  < TOL, f"Y width:  expected {width},  got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, f"Z height: expected {height}, got {bb_f.zlen}"
    
        # Volume: box minus cylinder
        actual_vol = result.val().Volume()
        cyl_vol_check = math.pi * (cyl_radius ** 2) * height
        expected_final_vol = length * width * height - cyl_vol_check
        assert abs(actual_vol - expected_final_vol) < TOL, (
            f"Volume: expected {expected_final_vol:.6f}, got {actual_vol:.6f}"
        )
    
        # Cylindrical face (the hollow cylinder wall)
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        )
    
        # Total face count: 6 box faces + 1 cylindrical = 7
        assert result.faces().size() == 7, (
            f"Total faces: expected 7, got {result.faces().size()}"
        )
    
        # Center of mass should be at origin (symmetric shape)
        com_f = cq.Shape.centerOfMass(result.val())
        assert abs(com_f.x) < TOL, f"CoM X: expected 0, got {com_f.x}"
        assert abs(com_f.y) < TOL, f"CoM Y: expected 0, got {com_f.y}"
        assert abs(com_f.z) < TOL, f"CoM Z: expected 0, got {com_f.z}"
    
        # The hole goes through: check that a point at the center axis is NOT inside the solid
        center_point = (0.0, 0.0, 0.0)
        assert not result.val().isInside(center_point), (
            "Center point (0,0,0) should be inside the hollow cylinder (not solid material)"
        )
    
        # A point inside the box wall (away from the hole) should be inside the solid
        wall_point = (0.45, 0.0, 0.0)  # near the +X face, outside the cylinder radius
        assert result.val().isInside(wall_point), (
            f"Wall point {wall_point} should be inside the solid material"
        )
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521895/gpt_generated.stl')
