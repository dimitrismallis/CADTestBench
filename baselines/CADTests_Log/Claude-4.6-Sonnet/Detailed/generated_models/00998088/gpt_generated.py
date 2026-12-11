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
        L = 1.5
        W = 0.413793
        H = 0.031034
    
        cut_L = (L - 1.28276) / 2   # = 0.10862
        cut_W = W - 0.31034          # = 0.103453
        fillet_r = 0.025
    
        print(f"[Params] Main plate: {L} x {W} x {H}")
        print(f"[Params] Cutout: {cut_L:.6f} x {cut_W:.6f}")
        print(f"[Params] Fillet radius: {fillet_r}")
    
        # --- Step 1: Create main rectangular plate ---
        # box() is centered at origin by default: spans X=[-0.75,0.75], Y=[-0.2069,0.2069], Z=[-H/2,H/2]
        result = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = L * W * H
        print(f"[Step 1 - Main plate] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Main plate] BBox zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 1 - Main plate] Expected: {L} x {W} x {H}")
        print(f"[Step 1 - Main plate] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Main plate] Faces: {result.faces().size()} (expected 6)")
        print(f"[Step 1 - Main plate] {'PASS' if abs(bb.xlen - L) < 0.001 and abs(bb.ylen - W) < 0.001 and abs(bb.zlen - H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the two filleted cutout profiles and cut them ---
        # Cutout positions: at left and right ends, centered in Y
        # Left cutout center:  X = -(L/2 - cut_L/2), Y = 0
        # Right cutout center: X = +(L/2 - cut_L/2), Y = 0
        # The fillet is on the two corners corresponding to the longer edge of the main rectangle
        # i.e., the outer corners (farthest from center in X) get filleted
    
        cx_offset = L / 2 - cut_L / 2  # = 0.75 - 0.05431 = 0.69569
    
        print(f"[Step 2] Cutout center X offset: ±{cx_offset:.6f}")
        print(f"[Step 2] Cutout dimensions: {cut_L:.6f} x {cut_W:.6f}, fillet_r={fillet_r}")
    
        def make_filleted_cutout(wp, cx, cy, cut_l, cut_w, fillet_radius, outer_x_sign):
            """
            Create a filleted rectangle cutout profile on the workplane.
            outer_x_sign: -1 for left cutout (fillet at -X corners), +1 for right cutout (fillet at +X corners)
            The two corners on the outer X side are filleted.
            """
            half_l = cut_l / 2
            half_w = cut_w / 2
            r = fillet_radius
    
            # Outer X coordinate (the edge aligned with plate boundary)
            ox = cx + outer_x_sign * half_l
            # Inner X coordinate (toward plate center)
            ix = cx - outer_x_sign * half_l
    
            # Approach point on top edge before outer top corner (r away from corner)
            top_approach_x = ox - outer_x_sign * r
    
            # Leave point on outer edge after outer top corner (r below corner)
            outer_top_leave = (ox, cy + half_w - r)
    
            # Approach point on outer edge before outer bottom corner (r above corner)
            outer_bot_approach = (ox, cy - half_w + r)
    
            # Leave point on bottom edge after outer bottom corner
            bot_leave_x = ox - outer_x_sign * r
    
            # Build the wire profile using lineTo and threePointArc
            profile = (
                wp
                .moveTo(ix, cy + half_w)
                .lineTo(top_approach_x, cy + half_w)
                .threePointArc(
                    (ox, cy + half_w),                        # midpoint: actual corner
                    (outer_top_leave[0], outer_top_leave[1])  # end of arc
                )
                .lineTo(outer_bot_approach[0], outer_bot_approach[1])
                .threePointArc(
                    (ox, cy - half_w),          # midpoint: actual corner
                    (bot_leave_x, cy - half_w)  # end of arc
                )
                .lineTo(ix, cy - half_w)
                .close()
            )
            return profile
    
        # --- Step 2a: Apply left cutout ---
        result = make_filleted_cutout(
            result.faces(">Z").workplane(),
            cx=-cx_offset, cy=0,
            cut_l=cut_L, cut_w=cut_W,
            fillet_radius=fillet_r,
            outer_x_sign=-1
        ).cutBlind(-H)
    
        # --- Debug: Step 2a (left cutout) ---
        bb = result.val().BoundingBox()
        vol_2a = result.val().Volume()
        print(f"[Step 2a - Left cutout] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2a - Left cutout] Volume: {vol_2a:.8f}")
        print(f"[Step 2a - Left cutout] Faces: {result.faces().size()}")
        print(f"[Step 2a - Left cutout] BBox unchanged: {'PASS' if abs(bb.xlen - L) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2a - Left cutout] Volume reduced: {'PASS' if vol_2a < expected_vol else 'MISMATCH'}")
    
        # --- Step 2b: Apply right cutout ---
        result = make_filleted_cutout(
            result.faces(">Z").workplane(),
            cx=+cx_offset, cy=0,
            cut_l=cut_L, cut_w=cut_W,
            fillet_radius=fillet_r,
            outer_x_sign=+1
        ).cutBlind(-H)
    
        # --- Debug: Step 2b (right cutout) ---
        bb = result.val().BoundingBox()
        vol_2b = result.val().Volume()
        # Approximate expected volume: plate minus two rectangular cutouts (no fillet correction)
        approx_cutout_area = cut_L * cut_W
        expected_vol_approx = L * W * H - 2 * approx_cutout_area * H
        print(f"[Step 2b - Right cutout] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2b - Right cutout] Volume: {vol_2b:.8f}")
        print(f"[Step 2b - Right cutout] Approx expected vol (no fillet correction): {expected_vol_approx:.8f}")
        print(f"[Step 2b - Right cutout] Faces: {result.faces().size()}")
        print(f"[Step 2b - Right cutout] BBox unchanged: {'PASS' if abs(bb.xlen - L) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2b - Right cutout] Volume reduced vs 2a: {'PASS' if vol_2b < vol_2a else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box should still match main plate
        assert abs(bb.xlen - L) < TOL, \
            f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, \
            f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, \
            f"Z height: expected {H}, got {bb.zlen}"
    
        # Box is centered at origin: zmin = -H/2, zmax = +H/2
        assert abs(bb.zmin - (-H / 2)) < TOL, \
            f"Z min: expected {-H/2:.6f}, got {bb.zmin:.6f}"
        assert abs(bb.zmax - (H / 2)) < TOL, \
            f"Z max: expected {H/2:.6f}, got {bb.zmax:.6f}"
    
        # Volume should be less than full plate (cutouts removed material)
        full_vol = L * W * H
        actual_vol = result.val().Volume()
        assert actual_vol < full_vol, \
            f"Volume should be less than full plate {full_vol:.6f}, got {actual_vol:.6f}"
    
        # Volume should be close to plate minus two rectangular cutouts
        # Allow 5% tolerance around the unfilleted cutout volume estimate
        unfilleted_vol = full_vol - 2 * cut_L * cut_W * H
        vol_tolerance = 0.05 * full_vol  # 5% of full plate volume
        assert abs(actual_vol - unfilleted_vol) < vol_tolerance, \
            f"Volume {actual_vol:.6f} deviates too much from unfilleted estimate {unfilleted_vol:.6f}"
    
        # Should have more than 6 faces (cutouts add faces)
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6, got {face_count}"
    
        # Symmetry: center of mass should be near origin in X, Y, and Z
        # (box is centered at origin, cutouts are symmetric)
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, \
            f"Center of mass X should be ~0, got {com.x}"
        assert abs(com.y) < TOL, \
            f"Center of mass Y should be ~0, got {com.y}"
        assert abs(com.z) < TOL, \
            f"Center of mass Z should be ~0 (box centered at origin), got {com.z}"
    
        # Check that cutout regions are empty (not inside solid)
        # Use a point well inside each cutout (away from fillet zones), at mid-height Z=0
        left_cutout_center = (-cx_offset, 0.0, 0.0)
        right_cutout_center = (+cx_offset, 0.0, 0.0)
        solid = result.val()
        assert not solid.isInside(left_cutout_center), \
            f"Left cutout center {left_cutout_center} should be outside solid"
        assert not solid.isInside(right_cutout_center), \
            f"Right cutout center {right_cutout_center} should be outside solid"
    
        # Check that center of plate is inside solid
        plate_center = (0.0, 0.0, 0.0)
        assert solid.isInside(plate_center), \
            f"Plate center {plate_center} should be inside solid"
    
        # Check that two cutouts were made: volume removed ~ 2 * single cutout volume
        single_cutout_vol = cut_L * cut_W * H
        vol_removed = full_vol - actual_vol
        assert vol_removed > single_cutout_vol, \
            f"Volume removed ({vol_removed:.6f}) should be > one cutout ({single_cutout_vol:.6f})"
        assert vol_removed < 3 * single_cutout_vol, \
            f"Volume removed ({vol_removed:.6f}) should be < 3x one cutout ({3*single_cutout_vol:.6f})"
    
        print(f"[Final] All assertions passed!")
        print(f"[Final] BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] BBox Z: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Final] Volume: {actual_vol:.8f} (full plate: {full_vol:.8f})")
        print(f"[Final] Volume removed: {vol_removed:.8f} (2x unfilleted cutout: {2*single_cutout_vol:.8f})")
        print(f"[Final] Face count: {face_count}")
        print(f"[Final] Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998088/gpt_generated.stl')
