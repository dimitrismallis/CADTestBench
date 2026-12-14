import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided)
        rect_len_x = 0.345
        # enforce "length approximately 1.5 times the width" in-plane
        rect_wid_y = rect_len_x / 1.5  # = 0.23
        rect_thk_z = 0.0024  # "marginally extruded"
    
        rod_cross_x = 0.00375
        rod_cross_y = 0.0075
        rod_height_z = 3.0 * rect_len_x  # = 1.035, "height is 3 times the length of the rectangle"
    
        TOL = 1e-4
    
        # --- Step 1: Base thin rectangle (plate) ---
        base = cq.Workplane("XY").box(rect_len_x, rect_wid_y, rect_thk_z, centered=True)
    
        # --- Debug: Step 1 ---
        bbs = base.val().BoundingBox()
        print("[Step 1 - Base plate] BoundingBox (x,y,z): "
              f"{bbs.xlen:.6f}, {bbs.ylen:.6f}, {bbs.zlen:.6f}")
        print("[Step 1 - Base plate] Expected (x,y,z): "
              f"{rect_len_x:.6f}, {rect_wid_y:.6f}, {rect_thk_z:.6f}")
        vol1 = base.val().Volume()
        exp_vol1 = rect_len_x * rect_wid_y * rect_thk_z
        print(f"[Step 1 - Base plate] Volume: {vol1:.12f}, expected: {exp_vol1:.12f}")
        print(f"[Step 1 - Base plate] Faces: {base.faces().size()} (expected: 6)")
        ratio = rect_len_x / rect_wid_y
        print(f"[Step 1 - Base plate] X/Y ratio: {ratio:.6f} (expected ~1.5)")
        print("[Step 1 - Base plate] "
              f"{'PASS' if (abs(bbs.xlen-rect_len_x)<TOL and abs(bbs.ylen-rect_wid_y)<TOL and abs(bbs.zlen-rect_thk_z)<TOL) else 'MISMATCH: base dimensions'}")
    
        # --- Step 2: Create rod (as separate solid) oriented upward ---
        # Interpret "pointing upwards" as Z being the rod height.
        rod = cq.Workplane("XY").box(rod_cross_x, rod_cross_y, rod_height_z, centered=True)
    
        # --- Debug: Step 2 ---
        bbr = rod.val().BoundingBox()
        print("[Step 2 - Rod solid] BoundingBox (x,y,z): "
              f"{bbr.xlen:.6f}, {bbr.ylen:.6f}, {bbr.zlen:.6f}")
        print("[Step 2 - Rod solid] Expected (x,y,z): "
              f"{rod_cross_x:.6f}, {rod_cross_y:.6f}, {rod_height_z:.6f}")
        vol2 = rod.val().Volume()
        exp_vol2 = rod_cross_x * rod_cross_y * rod_height_z
        print(f"[Step 2 - Rod solid] Volume: {vol2:.12f}, expected: {exp_vol2:.12f}")
        print(f"[Step 2 - Rod solid] Faces: {rod.faces().size()} (expected: 6)")
        print("[Step 2 - Rod solid] "
              f"{'PASS' if (abs(bbr.xlen-rod_cross_x)<TOL and abs(bbr.ylen-rod_cross_y)<TOL and abs(bbr.zlen-rod_height_z)<TOL) else 'MISMATCH: rod dimensions'}")
    
        # --- Step 3: Position rod at one corner on top of base, then union ---
        # Base is centered at origin. Its top surface is at +rect_thk_z/2.
        # Place rod so its bottom sits on that surface and it is at +X,+Y corner.
        base_top_z = rect_thk_z / 2.0
        rod_center_z = base_top_z + rod_height_z / 2.0
    
        # Put rod cross-section near corner: rod center at (x_corner - rod_cross_x/2, y_corner - rod_cross_y/2)
        corner_x = rect_len_x / 2.0
        corner_y = rect_wid_y / 2.0
        rod_center_x = corner_x - rod_cross_x / 2.0
        rod_center_y = corner_y - rod_cross_y / 2.0
    
        rod_pos = rod.translate((rod_center_x, rod_center_y, rod_center_z))
        result = base.union(rod_pos)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        print("[Step 3 - Union] BoundingBox (x,y,z): "
              f"{bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}")
        exp_z_total = rect_thk_z + rod_height_z  # from bottom of base to top of rod
        print("[Step 3 - Union] Expected approx:")
        print(f"  X span ~ {rect_len_x:.6f} (rod should not exceed base in X)")
        print(f"  Y span ~ max(base_y={rect_wid_y:.6f}, corner-rod might extend? expect base dominates)")
        print(f"  Z span ~ {exp_z_total:.6f} (base thickness + rod height)")
        vol3 = result.val().Volume()
        exp_vol3 = exp_vol1 + exp_vol2
        print(f"[Step 3 - Union] Volume: {vol3:.12f}, expected (sum): {exp_vol3:.12f}")
        print(f"[Step 3 - Union] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 3 - Union] Faces: {result.faces().size()} (>= 6 expected; union adds faces)")
        print("[Step 3 - Union] "
              f"{'PASS' if (abs(bb3.xlen-rect_len_x)<(10*TOL) and abs(bb3.zlen-exp_z_total)<(10*TOL)) else 'MISMATCH: overall size unexpected'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall expected extents:
        # X: base dominates (rod fully within base X by placement)
        # Y: base dominates (rod within base Y by placement)
        # Z: from -rect_thk_z/2 up to +rect_thk_z/2 + rod_height_z
        expected_x = rect_len_x
        expected_y = rect_wid_y
        expected_z = rect_thk_z + rod_height_z
    
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
    
        assert abs(bb.xlen - expected_x) < 1e-3, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < 1e-3, f"Overall Y width: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < 1e-3, f"Overall Z height: expected {expected_z}, got {bb.zlen}"
    
        # Check vertical placement: bottom at -rect_thk_z/2, top at -rect_thk_z/2 + rect_thk_z + rod_height_z
        assert abs(bb.zmin - (-rect_thk_z / 2.0)) < 1e-3, f"zmin: expected {-rect_thk_z/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (rect_thk_z / 2.0 + rod_height_z)) < 1e-3, f"zmax: expected {rect_thk_z/2.0 + rod_height_z}, got {bb.zmax}"
    
        # Volume should be sum since rod is sitting on top (no overlap except at interface plane, zero volume)
        expected_vol = exp_vol1 + exp_vol2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Face sanity: should be planar only (two boxes unioned). No cylinders.
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces >= 6, f"Expected at least 6 planar faces, got {plane_faces}"
    
        # Ensure rod height matches 3x base length
        assert abs(rod_height_z - 3.0 * rect_len_x) < 1e-9, (
            f"Rod height rule: expected {3.0*rect_len_x}, got {rod_height_z}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00019066/gpt_generated.stl')
