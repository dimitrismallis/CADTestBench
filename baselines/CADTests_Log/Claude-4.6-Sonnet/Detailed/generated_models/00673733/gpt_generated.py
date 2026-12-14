import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        width = 0.75          # cylinder height/length
        diameter = 0.249945   # cylinder diameter
        radius = diameter / 2  # 0.1249725
        z_offset = 0.125404   # translation of second cylinder along Z
        half_width = width / 2  # 0.375
    
        print(f"[Params] width={width}, diameter={diameter}, radius={radius:.6f}")
        print(f"[Params] z_offset={z_offset}, half_width={half_width}")
    
        # --- Step 1: Create Cylinder 1 ---
        # Cylinder oriented along Y-axis using XZ plane.
        # Extrusion from XZ plane goes in -Y direction (0 to -0.75).
        # We then translate +width so it spans 0 to +width in Y,
        # allowing the final -half_width translation to center it.
        cyl1 = (
            cq.Workplane("XZ")
            .circle(radius)
            .extrude(width)
            .translate((0, width, 0))  # shift to span Y: 0 to +width
        )
    
        # --- Debug: Step 1 ---
        bb1 = cyl1.val().BoundingBox()
        print(f"[Step 1 - Cyl1] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - Cyl1] ymin={bb1.ymin:.6f}, ymax={bb1.ymax:.6f}")
        print(f"[Step 1 - Cyl1] Expected: x~{diameter:.6f}, y~{width:.6f}, z~{diameter:.6f}")
        vol1 = cyl1.val().Volume()
        expected_vol1 = math.pi * radius**2 * width
        print(f"[Step 1 - Cyl1] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Cyl1] Faces: {cyl1.faces().size()} (expected 3)")
        pass1 = (abs(bb1.xlen - diameter) < 0.001 and 
                  abs(bb1.ylen - width) < 0.001 and 
                  abs(bb1.ymin) < 0.001 and 
                  abs(bb1.ymax - width) < 0.001)
        print(f"[Step 1 - Cyl1] {'PASS' if pass1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create Cylinder 2 (same dims, translated by z_offset along Z) ---
        # Same construction as cyl1 but also offset in Z by z_offset
        cyl2 = (
            cq.Workplane("XZ")
            .circle(radius)
            .extrude(width)
            .translate((0, width, z_offset))  # shift Y same as cyl1, plus Z offset
        )
    
        # --- Debug: Step 2 ---
        bb2 = cyl2.val().BoundingBox()
        print(f"[Step 2 - Cyl2] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cyl2] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f}")
        print(f"[Step 2 - Cyl2] Expected zmin~{-radius+z_offset:.6f}, zmax~{radius+z_offset:.6f}")
        vol2 = cyl2.val().Volume()
        print(f"[Step 2 - Cyl2] Volume: {vol2:.6f}, Expected: {expected_vol1:.6f}")
        pass2 = abs(vol2 - expected_vol1) < 0.0001
        print(f"[Step 2 - Cyl2] {'PASS' if pass2 else 'MISMATCH: volume wrong'}")
    
        # --- Step 3: Subtract Cylinder 2 from Cylinder 1 to form crescent ---
        crescent = cyl1.cut(cyl2)
    
        # --- Debug: Step 3 ---
        bb3 = crescent.val().BoundingBox()
        vol3 = crescent.val().Volume()
        print(f"[Step 3 - Crescent] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Crescent] ymin={bb3.ymin:.6f}, ymax={bb3.ymax:.6f}")
        print(f"[Step 3 - Crescent] Volume: {vol3:.6f}")
        print(f"[Step 3 - Crescent] Volume < Cyl1 volume: {vol3 < vol1}")
        print(f"[Step 3 - Crescent] Faces: {crescent.faces().size()}")
        pass3 = vol3 < vol1 and vol3 > 0
        print(f"[Step 3 - Crescent] {'PASS' if pass3 else 'MISMATCH: crescent volume issue'}")
    
        # --- Step 4: Translate by half width in negative Y direction to center ---
        # Crescent spans Y: 0 to +width. Translating by -half_width centers it at -half_width to +half_width
        result = crescent.translate((0, -half_width, 0))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - Translated] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Translated] ymin={bb4.ymin:.6f}, ymax={bb4.ymax:.6f}")
        print(f"[Step 4 - Translated] Volume: {vol4:.6f}")
        print(f"[Step 4 - Translated] Expected ymin~{-half_width:.6f}, ymax~{half_width:.6f}")
        pass4 = (abs(bb4.ymin - (-half_width)) < 0.001 and 
                  abs(bb4.ymax - half_width) < 0.001)
        print(f"[Step 4 - Translated] {'PASS' if pass4 else 'MISMATCH: Y translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
    
        # X extent should equal diameter
        assert abs(bb.xlen - diameter) < TOL, f"X extent: expected ~{diameter}, got {bb.xlen}"
    
        # Y extent should equal width
        assert abs(bb.ylen - width) < TOL, f"Y extent (width): expected ~{width}, got {bb.ylen}"
    
        # Y should be centered: ymin = -half_width, ymax = +half_width
        assert abs(bb.ymin - (-half_width)) < TOL, f"Y min: expected ~{-half_width}, got {bb.ymin}"
        assert abs(bb.ymax - half_width) < TOL, f"Y max: expected ~{half_width}, got {bb.ymax}"
    
        # Volume: crescent is less than full cylinder (material removed)
        vol = result.val().Volume()
        assert vol > 0, f"Volume must be positive, got {vol}"
        assert vol < expected_vol1, f"Crescent volume must be less than full cylinder: {vol} >= {expected_vol1}"
    
        # Z extent: crescent should be less than full diameter (cyl2 cuts into it from one side)
        assert bb.zlen < diameter + TOL, f"Z extent should be <= diameter: {bb.zlen}"
        assert bb.zlen > 0, f"Z extent must be positive: {bb.zlen}"
    
        # Face count: crescent has more faces than a plain cylinder (cut adds faces)
        face_count = result.faces().size()
        assert face_count >= 3, f"Face count should be >= 3, got {face_count}"
    
        # Verify crescent shape: a point inside cyl1 but outside cyl2 should be inside result
        # Point at z slightly below z_offset (in cyl1 but not cyl2 after centering)
        test_point_inside = cq.Vector(0, 0, -radius * 0.5)  # near bottom of cyl1 in Z
        assert result.val().isInside(test_point_inside), \
            f"Point {test_point_inside} should be inside crescent"
    
        # Verify a point that was cut away is NOT inside result
        # Point at z = radius + z_offset/2 (inside cyl2 region, should be cut away)
        test_point_outside = cq.Vector(0, 0, radius * 0.9 + z_offset)
        assert not result.val().isInside(test_point_outside), \
            f"Point {test_point_outside} should be outside crescent (cut region)"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] Volume={vol:.6f}, Faces={face_count}, BBox=({bb.xlen:.4f}, {bb.ylen:.4f}, {bb.zlen:.4f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00673733/gpt_generated.stl')
