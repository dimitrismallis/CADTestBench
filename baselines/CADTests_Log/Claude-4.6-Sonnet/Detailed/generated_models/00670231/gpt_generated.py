import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Step 1: Create the base rectangular box ---
        # Length=0.9 (X), Width=1.5 (Y), Height=0.75 (Z)
        result = cq.Workplane("XY").box(0.9, 1.5, 0.75)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = 0.9 * 1.5 * 0.75
        face_count = result.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Box] Expected: 0.9 x 1.5 x 0.75")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Box] Faces: {face_count} (expected: 6 for a box)")
        print(f"[Step 1 - Base Box] Box spans X: {bb.xmin:.4f} to {bb.xmax:.4f}")
        print(f"[Step 1 - Base Box] Box spans Y: {bb.ymin:.4f} to {bb.ymax:.4f}")
        print(f"[Step 1 - Base Box] Box spans Z: {bb.zmin:.4f} to {bb.zmax:.4f}")
        print(f"[Step 1 - Base Box] X: {'PASS' if abs(bb.xlen - 0.9) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Y: {'PASS' if abs(bb.ylen - 1.5) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Z: {'PASS' if abs(bb.zlen - 0.75) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Volume: {'PASS' if abs(vol - expected_vol) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - Base Box] Faces: {'PASS' if face_count == 6 else 'MISMATCH'}")
    
        # --- Step 2: Add circular through-hole ---
        # Hole diameter = 0.45, radius = 0.225
        # Box is centered at origin: X spans -0.45 to +0.45, Y spans -0.75 to +0.75
        # Offset 0.075 units to the LEFT (negative X direction) from center
        # So hole center is at X = -0.075, Y = 0
        # Hole spans X: -0.075 - 0.225 = -0.300  to  -0.075 + 0.225 = +0.150
        hole_diameter = 0.45
        hole_radius = hole_diameter / 2.0   # 0.225
        hole_offset_x = -0.075  # offset towards left (negative X)
    
        result = (
            result
            .faces(">Z")
            .workplane()
            .center(hole_offset_x, 0)
            .hole(hole_diameter)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        hole_vol = math.pi * hole_radius ** 2 * 0.75
        expected_vol2 = expected_vol - hole_vol
        cyl_faces = result.faces("%Cylinder").size()
        total_faces = result.faces().size()
        solid = result.val()
    
        print(f"\n[Step 2 - Hole] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Hole] Box spans X: {bb2.xmin:.4f} to {bb2.xmax:.4f}")
        print(f"[Step 2 - Hole] Volume: {vol2:.6f} (expected: ~{expected_vol2:.6f})")
        print(f"[Step 2 - Hole] Cylindrical faces: {cyl_faces} (expected: 1)")
        print(f"[Step 2 - Hole] Total faces: {total_faces} (expected: 7)")
        print(f"[Step 2 - Hole] BBox unchanged: {'PASS' if abs(bb2.xlen - 0.9) < 0.001 and abs(bb2.ylen - 1.5) < 0.001 and abs(bb2.zlen - 0.75) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Volume reduced: {'PASS' if vol2 < expected_vol else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Volume match: {'PASS' if abs(vol2 - expected_vol2) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Hole] Cylindrical face: {'PASS' if cyl_faces == 1 else 'MISMATCH'}")
    
        # Hole center at (-0.075, 0, 0) — should be OUTSIDE solid (inside hole)
        p_hole_center = (hole_offset_x, 0.0, 0.0)
        print(f"[Step 2 - Hole] Point at hole center {p_hole_center}: inside={solid.isInside(p_hole_center)} (expected: False)")
        print(f"[Step 2 - Hole] Hole center check: {'PASS' if not solid.isInside(p_hole_center) else 'MISMATCH'}")
    
        # X=0.075 is within hole (hole right edge = -0.075+0.225 = +0.150 > 0.075) → NOT in solid
        p_in_hole = (0.075, 0.0, 0.0)
        print(f"[Step 2 - Hole] Point at {p_in_hole}: inside={solid.isInside(p_in_hole)} (expected: False — within hole)")
        print(f"[Step 2 - Hole] In-hole check: {'PASS' if not solid.isInside(p_in_hole) else 'MISMATCH'}")
    
        # X=0.25 is beyond hole right edge (+0.150) → inside solid
        p_right_solid = (0.25, 0.0, 0.0)
        print(f"[Step 2 - Hole] Point at {p_right_solid}: inside={solid.isInside(p_right_solid)} (expected: True)")
        print(f"[Step 2 - Hole] Right solid check: {'PASS' if solid.isInside(p_right_solid) else 'MISMATCH'}")
    
        # X=-0.40 is inside box (box spans -0.45 to +0.45) and left of hole (hole left edge=-0.300)
        # so it IS in solid material
        p_left_solid = (-0.40, 0.0, 0.0)
        print(f"[Step 2 - Hole] Point at {p_left_solid}: inside={solid.isInside(p_left_solid)} (expected: True — left of hole, inside box)")
        print(f"[Step 2 - Hole] Left solid check: {'PASS' if solid.isInside(p_left_solid) else 'MISMATCH'}")
    
        # X=-0.50 is outside box (box xmin=-0.45) → NOT in solid
        p_outside_box = (-0.50, 0.0, 0.0)
        print(f"[Step 2 - Hole] Point at {p_outside_box}: inside={solid.isInside(p_outside_box)} (expected: False — outside box)")
        print(f"[Step 2 - Hole] Outside box check: {'PASS' if not solid.isInside(p_outside_box) else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - 0.9) < TOL, f"X dimension: expected 0.9, got {bb_final.xlen}"
        assert abs(bb_final.ylen - 1.5) < TOL, f"Y dimension: expected 1.5, got {bb_final.ylen}"
        assert abs(bb_final.zlen - 0.75) < TOL, f"Z dimension: expected 0.75, got {bb_final.zlen}"
    
        # Box centered at origin: X spans -0.45 to +0.45
        assert abs(bb_final.xmin - (-0.45)) < TOL, f"X min: expected -0.45, got {bb_final.xmin}"
        assert abs(bb_final.xmax - 0.45) < TOL, f"X max: expected +0.45, got {bb_final.xmax}"
    
        # Volume check: solid box minus cylindrical hole
        vol_final = result.val().Volume()
        solid_vol = 0.9 * 1.5 * 0.75
        hole_vol_final = math.pi * hole_radius ** 2 * 0.75
        expected_vol_final = solid_vol - hole_vol_final
        assert abs(vol_final - expected_vol_final) < TOL, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Face count: 7 (top, bottom, 4 sides, 1 cylinder wall)
        total_faces_final = result.faces().size()
        assert total_faces_final == 7, \
            f"Total faces: expected 7, got {total_faces_final}"
    
        # Cylindrical face count (the hole wall)
        cyl_faces_final = result.faces("%Cylinder").size()
        assert cyl_faces_final == 1, \
            f"Cylindrical faces: expected 1, got {cyl_faces_final}"
    
        solid_final = result.val()
    
        # Hole center (-0.075, 0, 0) should be OUTSIDE solid (inside hole)
        assert not solid_final.isInside((hole_offset_x, 0.0, 0.0)), \
            f"Hole center {(hole_offset_x, 0.0, 0.0)} should be outside solid"
    
        # X=0.075 is within hole radius → outside solid
        assert not solid_final.isInside((0.075, 0.0, 0.0)), \
            f"Point (0.075, 0, 0) is within hole, should be outside solid"
    
        # X=0.25 is beyond hole right edge (0.150) → inside solid
        assert solid_final.isInside((0.25, 0.0, 0.0)), \
            f"Point (0.25, 0, 0) should be inside solid (beyond hole right edge)"
    
        # X=-0.40 is left of hole left edge (-0.300) but inside box (-0.45 to +0.45) → inside solid
        assert solid_final.isInside((-0.40, 0.0, 0.0)), \
            f"Point (-0.40, 0, 0) should be inside solid (left of hole, within box bounds)"
    
        # X=-0.50 is outside box (xmin=-0.45) → outside solid
        assert not solid_final.isInside((-0.50, 0.0, 0.0)), \
            f"Point (-0.50, 0, 0) should be outside solid (beyond box left edge at -0.45)"
    
        print("\n[Final Verification] All assertions PASSED!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670231/gpt_generated.stl')
