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
        # --- Step 1: Base cylinder, diameter=1.5, height=0.06 ---
        base_cyl = cq.Workplane("XY").cylinder(0.06, 0.75)
    
        # --- Debug: Step 1 ---
        bb = base_cyl.val().BoundingBox()
        vol = base_cyl.val().Volume()
        expected_vol = math.pi * (0.75**2) * 0.06
        print(f"[Step 1 - Base Cylinder] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Cylinder] Expected: x=1.5, y=1.5, z=0.06")
        print(f"[Step 1 - Base Cylinder] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Cylinder] Faces: {base_cyl.faces().size()}")
        print(f"[Step 1 - Base Cylinder] {'PASS' if abs(bb.xlen - 1.5) < 0.01 and abs(bb.ylen - 1.5) < 0.01 and abs(bb.zlen - 0.06) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Second cylinder, diameter=0.75, height=0.375, centered at origin ---
        # The second cylinder is placed in the middle of the first one (same XY center)
        # It extends from z=-0.375/2 to z=0.375/2 if centered, but since base is 0.06 tall
        # centered at z=0, the second cylinder also centered at z=0 makes sense
        second_cyl = cq.Workplane("XY").cylinder(0.375, 0.375)
    
        # --- Debug: Step 2 ---
        bb2 = second_cyl.val().BoundingBox()
        vol2 = second_cyl.val().Volume()
        expected_vol2 = math.pi * (0.375**2) * 0.375
        print(f"[Step 2 - Second Cylinder] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Second Cylinder] Expected: x=0.75, y=0.75, z=0.375")
        print(f"[Step 2 - Second Cylinder] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Second Cylinder] {'PASS' if abs(bb2.xlen - 0.75) < 0.01 and abs(bb2.ylen - 0.75) < 0.01 and abs(bb2.zlen - 0.375) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union base cylinder and second cylinder ---
        result = base_cyl.union(second_cyl)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Union volume = base + second - intersection
        # Intersection: second cylinder (r=0.375) fully inside base (r=0.75) in XY
        # Intersection height = min(0.06/2, 0.375/2) * 2 = 0.06 (base is shorter, both centered at z=0)
        vol_intersection = math.pi * (0.375**2) * 0.06
        expected_vol3 = expected_vol + expected_vol2 - vol_intersection
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Union] Expected: x=1.5, y=1.5, z=0.375")
        print(f"[Step 3 - Union] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - 1.5) < 0.01 and abs(bb3.ylen - 1.5) < 0.01 and abs(bb3.zlen - 0.375) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Cut rectangle from the right side of the second cylinder ---
        # Rectangle: length=0.21 (x-direction), width=0.45 (y-direction)
        # Padding=0.12 from edge of first cylinder (radius=0.75)
        # Right edge of rectangle at x = 0.75 - 0.12 = 0.63
        # Center of rectangle in x: 0.63 - 0.21/2 = 0.525
        # Center of rectangle in y: 0 (centered)
        # Cut through full height of the combined solid (z from -0.375/2 to 0.375/2)
        rect_center_x = 0.75 - 0.12 - 0.21 / 2  # = 0.525
        rect_center_y = 0.0
        rect_length = 0.21
        rect_width = 0.45
        cut_height = 0.375  # cut through full height
    
        rect_cut = (
            cq.Workplane("XY")
            .center(rect_center_x, rect_center_y)
            .rect(rect_length, rect_width)
            .extrude(cut_height, both=True)
        )
    
        # --- Debug: Step 4 (cut box) ---
        bb4 = rect_cut.val().BoundingBox()
        print(f"[Step 4 - Cut Box] BoundingBox: x={bb4.xlen:.4f}, y={bb4.ylen:.4f}, z={bb4.zlen:.4f}")
        print(f"[Step 4 - Cut Box] Expected: x=0.21, y=0.45, z=0.75")
        print(f"[Step 4 - Cut Box] Center x: {(bb4.xmin + bb4.xmax)/2:.4f}, Expected: {rect_center_x:.4f}")
        print(f"[Step 4 - Cut Box] {'PASS' if abs(bb4.xlen - 0.21) < 0.01 and abs(bb4.ylen - 0.45) < 0.01 else 'MISMATCH: cut box dimensions wrong'}")
    
        result = result.cut(rect_cut)
    
        # --- Debug: Step 4 (after cut) ---
        bb5 = result.val().BoundingBox()
        vol5 = result.val().Volume()
        print(f"[Step 4 - After Cut] BoundingBox: x={bb5.xlen:.4f}, y={bb5.ylen:.4f}, z={bb5.zlen:.4f}")
        print(f"[Step 4 - After Cut] Volume: {vol5:.6f}")
        print(f"[Step 4 - After Cut] Faces: {result.faces().size()}")
        # Volume should be less than union volume
        print(f"[Step 4 - After Cut] Volume reduced: {'PASS' if vol5 < vol3 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Bounding box: x should still be ~1.5 (left side of base cylinder untouched)
        # z should be 0.375 (second cylinder height)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 1.5) < TOL, f"Final X: expected ~1.5, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 1.5) < TOL, f"Final Y: expected ~1.5, got {bb_final.ylen}"
        assert abs(bb_final.zlen - 0.375) < TOL, f"Final Z: expected 0.375, got {bb_final.zlen}"
    
        # Volume: union volume minus the cut portion
        # Cut box intersects with the solid; compute approximate cut volume
        # The cut box is at x=[0.525-0.105, 0.525+0.105]=[0.42, 0.63], y=[-0.225, 0.225]
        # This region is within the base cylinder (r=0.75) and partially within second cylinder (r=0.375)
        # Just verify volume is less than union and greater than 0
        vol_final = result.val().Volume()
        assert vol_final > 0, f"Volume must be positive, got {vol_final}"
        assert vol_final < vol3, f"Volume after cut must be less than union volume {vol3:.6f}, got {vol_final:.6f}"
    
        # Check the solid has cylindrical faces (from both cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 2, f"Expected at least 2 cylindrical faces, got {cyl_faces}"
    
        # Check the rectangle cut created planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces >= 3, f"Expected at least 3 planar faces (top, bottom, rect sides), got {planar_faces}"
    
        # Verify the cut is on the right side: check that a point inside the cut region is NOT inside the solid
        # Point at center of cut box, at z=0
        cut_test_point = (rect_center_x, 0.0, 0.0)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(cut_test_point)
        assert not is_inside, f"Point {cut_test_point} should be outside (cut region), but is inside the solid"
    
        # Verify a point on the left side of the base cylinder IS inside
        left_test_point = (-0.3, 0.0, 0.0)
        assert solid_shape.isInside(left_test_point), f"Point {left_test_point} should be inside the solid"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] BoundingBox: {bb_final.xlen:.4f} x {bb_final.ylen:.4f} x {bb_final.zlen:.4f}")
        print(f"[Final Verification] Volume: {vol_final:.6f}")
        print(f"[Final Verification] Cylindrical faces: {cyl_faces}")
        print(f"[Final Verification] Planar faces: {planar_faces}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00520671/gpt_generated.stl')
