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
        L = 0.75      # length (X)
        W = 0.5       # width (Y)
        H = 0.375     # height (Z)
        D_semi = 0.5357   # diameter of semi-circle
        R_semi = D_semi / 2.0  # radius = 0.26785
    
        # --- Step 1: Create the base rectangular box ---
        # Box centered at origin: X in [-0.375, 0.375], Y in [-0.25, 0.25], Z in [-0.1875, 0.1875]
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
        print(f"[Step 1 - Base Box] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Box] Expected:    x={L}, y={W}, z={H}")
        print(f"[Step 1 - Base Box] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Base Box] Face count: {face_count} (expected 6 for a box)")
        print(f"[Step 1 - Base Box] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Build the semi-circular cutter ---
        # The semi-circle sits on the +Y face (Y = +0.25, the longer 0.75 x 0.375 face).
        # Flat edge: along X at Y = +W/2 = +0.25 (on the face surface).
        # Arc: extends inward in -Y direction, reaching Y = W/2 - R_semi = 0.25 - 0.26785 = -0.01785
        # The semi-circle cross-section is in the XY plane.
        # The cutter is extruded along Z (through the full height H), centered at Z=0.
        #
        # Semi-circle profile in XY plane:
        #   Start: (-R_semi, W/2)  [left end of flat edge]
        #   Line to: (+R_semi, W/2)  [right end of flat edge]
        #   Arc through: (0, W/2 - R_semi)  [bottom of arc, inward]
        #   Back to: (-R_semi, W/2)  [close]
    
        # Build cutter: sketch on XY plane, extrude ±H/2 in Z
        cutter = (
            cq.Workplane("XY")
            .moveTo(-R_semi, W/2)
            .lineTo(R_semi, W/2)
            .threePointArc((0, W/2 - R_semi), (-R_semi, W/2))
            .close()
            .extrude(H/2, both=True)   # extrude H/2 in both +Z and -Z → total height H
        )
    
        # --- Debug: Step 2 - Cutter geometry ---
        bb_cut = cutter.val().BoundingBox()
        vol_cut = cutter.val().Volume()
        semi_area = math.pi * R_semi**2 / 2.0
        expected_cut_vol = semi_area * H
        print(f"[Step 2 - Cutter] BoundingBox: x={bb_cut.xlen:.4f}, y={bb_cut.ylen:.4f}, z={bb_cut.zlen:.4f}")
        print(f"[Step 2 - Cutter] Expected:    x~{2*R_semi:.4f}, y~{R_semi:.4f}, z~{H:.4f}")
        print(f"[Step 2 - Cutter] X range: {bb_cut.xmin:.4f} to {bb_cut.xmax:.4f} (expected -{R_semi:.4f} to +{R_semi:.4f})")
        print(f"[Step 2 - Cutter] Y range: {bb_cut.ymin:.4f} to {bb_cut.ymax:.4f} (expected {W/2-R_semi:.4f} to {W/2:.4f})")
        print(f"[Step 2 - Cutter] Z range: {bb_cut.zmin:.4f} to {bb_cut.zmax:.4f} (expected -{H/2:.4f} to +{H/2:.4f})")
        print(f"[Step 2 - Cutter] Volume: {vol_cut:.6f}, Expected: {expected_cut_vol:.6f}")
        x_ok = abs(bb_cut.xlen - 2*R_semi) < 0.001
        y_ok = abs(bb_cut.ylen - R_semi) < 0.001
        z_ok = abs(bb_cut.zlen - H) < 0.001
        vol_ok = abs(vol_cut - expected_cut_vol) / expected_cut_vol < 0.02
        print(f"[Step 2 - Cutter] Dims: {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH'}")
        print(f"[Step 2 - Cutter] Volume: {'PASS' if vol_ok else 'MISMATCH'}")
    
        # --- Step 3: Subtract the cutter from the box ---
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol - expected_cut_vol
        face_count3 = result.faces().size()
        cyl_faces3 = result.faces("%Cylinder").size()
        print(f"[Step 3 - After Cut] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - After Cut] Volume: {vol3:.6f}, Expected ~{expected_vol3:.6f}")
        print(f"[Step 3 - After Cut] Face count: {face_count3}")
        print(f"[Step 3 - After Cut] Cylindrical faces: {cyl_faces3} (expected >= 1)")
        print(f"[Step 3 - After Cut] Volume check: {'PASS' if abs(vol3 - expected_vol3) / expected_vol3 < 0.02 else 'MISMATCH: volume off'}")
        print(f"[Step 3 - After Cut] Cyl face check: {'PASS' if cyl_faces3 >= 1 else 'MISMATCH: no cylindrical face'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb_final = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_final.xlen - L) < TOL, \
            f"X length: expected {L}, got {bb_final.xlen}"
        assert abs(bb_final.zlen - H) < TOL, \
            f"Z height: expected {H}, got {bb_final.zlen}"
        # Y: box spans -0.25 to +0.25; cutout goes from +0.25 inward to +0.25-R_semi=-0.01785
        # The solid still has material at Y=-0.25, so ylen should still be W=0.5
        assert abs(bb_final.ylen - W) < TOL, \
            f"Y width: expected {W}, got {bb_final.ylen}"
    
        # Z range: box is centered at Z=0, spans -H/2 to +H/2
        assert abs(bb_final.zmin - (-H/2)) < TOL, \
            f"Z min: expected {-H/2}, got {bb_final.zmin}"
        assert abs(bb_final.zmax - (H/2)) < TOL, \
            f"Z max: expected {H/2}, got {bb_final.zmax}"
    
        # Volume check: box volume minus semi-circle cross-section * height
        vol_final = result.val().Volume()
        semi_area_final = math.pi * R_semi**2 / 2.0
        cutout_vol_final = semi_area_final * H
        expected_vol_final = L * W * H - cutout_vol_final
        assert abs(vol_final - expected_vol_final) / expected_vol_final < 0.02, \
            f"Volume: expected ~{expected_vol_final:.6f}, got {vol_final:.6f}"
    
        # Must have at least 1 cylindrical face (from the semi-circle cutout arc)
        assert result.faces("%Cylinder").size() >= 1, \
            f"Expected at least 1 cylindrical face, got {result.faces('%Cylinder').size()}"
    
        # Must have more than 6 faces (box=6, cutout adds planar + cylindrical faces)
        assert result.faces().size() > 6, \
            f"Expected more than 6 faces, got {result.faces().size()}"
    
        # The cutout should be accessible from the +Y face direction
        # Check that a point inside the expected cutout region is NOT inside the solid
        # Point at center of semi-circle, slightly inside: (0, W/2 - R_semi/2, 0)
        test_point_outside = (0, W/2 - R_semi/2, 0)
        solid_shape = result.val()
        is_inside = solid_shape.isInside(test_point_outside)
        print(f"[Final Verification] Point {test_point_outside} inside solid: {is_inside} (expected False - should be in cutout)")
        assert not is_inside, \
            f"Point {test_point_outside} should be in the cutout (not inside solid), but isInside={is_inside}"
    
        # A point well inside the box but away from cutout should be inside
        test_point_inside = (-L/4, -W/4, 0)
        is_inside2 = solid_shape.isInside(test_point_inside)
        print(f"[Final Verification] Point {test_point_inside} inside solid: {is_inside2} (expected True)")
        assert is_inside2, \
            f"Point {test_point_inside} should be inside the solid, but isInside={is_inside2}"
    
        print(f"\n[Final Verification] All assertions passed!")
        print(f"[Final Verification] Volume: {vol_final:.6f} (expected ~{expected_vol_final:.6f})")
        print(f"[Final Verification] BBox: {bb_final.xlen:.4f} x {bb_final.ylen:.4f} x {bb_final.zlen:.4f}")
        print(f"[Final Verification] Faces: {result.faces().size()}, Cylindrical: {result.faces('%Cylinder').size()}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00995759/gpt_generated.stl')
