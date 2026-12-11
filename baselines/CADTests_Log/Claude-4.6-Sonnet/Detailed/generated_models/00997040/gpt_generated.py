import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Dimensions ---
        rect_w = 0.042       # rectangle width (X)
        rect_h = 0.0018      # rectangle height (Z)
        sq1_side = 0.021     # square 1 side
        sq2_side = 0.0192    # square 2 side
        depth = 0.84         # extrusion depth (Y)
    
        # --- Derived coordinates ---
        sq1_x_left  = rect_w / 2          # = 0.021
        sq1_x_right = rect_w              # = 0.042
        sq1_z_bot   = rect_h              # = 0.0018
        sq1_z_top   = rect_h + sq1_side   # = 0.0228
    
        sq2_x_right = sq1_x_right                  # = 0.042
        sq2_x_left  = sq1_x_right - sq2_side       # = 0.0228
        sq2_z_bot   = sq1_z_top                    # = 0.0228
        sq2_z_top   = sq1_z_top + sq2_side         # = 0.042
    
        print(f"[Dims] rect: ({0},{0}) to ({rect_w},{rect_h})")
        print(f"[Dims] sq1:  ({sq1_x_left},{sq1_z_bot}) to ({sq1_x_right},{sq1_z_top})")
        print(f"[Dims] sq2:  ({sq2_x_left},{sq2_z_bot}) to ({sq2_x_right},{sq2_z_top})")
        print(f"[Dims] depth: {depth}")
    
        # --- Step 1: Build the closed 2D profile ---
        # Profile in XZ plane, extruded along Y
        # Vertices (X, Z):
        # (0,0) -> (rect_w,0) -> (rect_w, sq2_z_top) -> (sq2_x_left, sq2_z_top)
        # -> (sq2_x_left, sq2_z_bot) -> (sq1_x_left, sq1_z_top)
        # -> (sq1_x_left, sq1_z_bot) -> (0, sq1_z_bot) -> (0, 0)
        profile = (
            cq.Workplane("XZ")
            .moveTo(0, 0)
            .lineTo(rect_w, 0)
            .lineTo(rect_w, sq2_z_top)
            .lineTo(sq2_x_left, sq2_z_top)
            .lineTo(sq2_x_left, sq2_z_bot)
            .lineTo(sq1_x_left, sq1_z_top)
            .lineTo(sq1_x_left, sq1_z_bot)
            .lineTo(0, sq1_z_bot)
            .lineTo(0, 0)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = len(profile.vals())
        print(f"[Step 1 - Profile] Wire count: {wire_count}")
        print(f"[Step 1 - Profile] Expected: 1 closed wire")
        print(f"[Step 1 - Profile] {'PASS' if wire_count == 1 else 'MISMATCH'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"[Step 2 - Extrude] ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}")
        print(f"[Step 2 - Extrude] zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
        print(f"[Step 2 - Extrude] Expected: x≈{rect_w:.6f}, y≈{depth:.6f}, z≈{sq2_z_top:.6f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - rect_w) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - depth) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - sq2_z_top) < 1e-4 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        rect_area = rect_w * rect_h
        sq1_area  = sq1_side * sq1_side
        sq2_area  = sq2_side * sq2_side
        profile_area = rect_area + sq1_area + sq2_area
        expected_vol = profile_area * depth
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Expected volume: {expected_vol:.8f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        print(f"[Step 2 - Extrude] Expected faces: 10 (8 side + 2 end)")
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 10 else 'MISMATCH'}")
    
        # --- Debug: Step 3 - isInside checks ---
        solid = result.val()
        # Use points well inside each region, away from boundaries
        # Rectangle region: x in [0, 0.042], z in [0, 0.0018], y in [ymin, ymax]
        y_mid = (bb.ymin + bb.ymax) / 2.0
        pt_rect = (rect_w * 0.3, y_mid, rect_h * 0.3)
        # Square1 region: x in [0.021, 0.042], z in [0.0018, 0.0228]
        pt_sq1  = (sq1_x_left + sq1_side * 0.3, y_mid, sq1_z_bot + sq1_side * 0.3)
        # Square2 region: x in [0.0228, 0.042], z in [0.0228, 0.042]
        pt_sq2  = (sq2_x_left + sq2_side * 0.3, y_mid, sq2_z_bot + sq2_side * 0.3)
        # Notch region (should be OUTSIDE): x in [0, 0.021], z in [0.0018, 0.0228]
        pt_notch = (sq1_x_left * 0.3, y_mid, sq1_z_bot + sq1_side * 0.3)
    
        print(f"[Step 3 - isInside] y_mid = {y_mid:.4f}")
        print(f"[Step 3 - isInside] pt_rect  = {pt_rect}  -> inside: {solid.isInside(pt_rect)}")
        print(f"[Step 3 - isInside] pt_sq1   = {pt_sq1}   -> inside: {solid.isInside(pt_sq1)}")
        print(f"[Step 3 - isInside] pt_sq2   = {pt_sq2}   -> inside: {solid.isInside(pt_sq2)}")
        print(f"[Step 3 - isInside] pt_notch = {pt_notch} -> inside: {solid.isInside(pt_notch)} (expected False)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - rect_w) < TOL, \
            f"X extent: expected {rect_w}, got {bb.xlen}"
        assert abs(bb.ylen - depth) < TOL, \
            f"Y extent (depth): expected {depth}, got {bb.ylen}"
        assert abs(bb.zlen - sq2_z_top) < TOL, \
            f"Z extent: expected {sq2_z_top}, got {bb.zlen}"
    
        # Bounding box origin (profile starts at 0,0)
        assert bb.xmin >= -TOL, f"xmin should be ~0, got {bb.xmin}"
        assert bb.zmin >= -TOL, f"zmin should be ~0, got {bb.zmin}"
    
        # Volume check
        rect_area = rect_w * rect_h
        sq1_area  = sq1_side * sq1_side
        sq2_area  = sq2_side * sq2_side
        profile_area = rect_area + sq1_area + sq2_area
        expected_vol = profile_area * depth
        assert abs(result.val().Volume() - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {result.val().Volume():.8f}"
    
        # Face count: 8 profile edges → 8 side faces + 2 end caps = 10
        assert result.faces().size() == 10, \
            f"Face count: expected 10, got {result.faces().size()}"
    
        # isInside checks using well-interior points
        solid = result.val()
        y_mid = (bb.ymin + bb.ymax) / 2.0
    
        # Points inside each sub-region of the profile
        pt_rect  = (rect_w * 0.3,                    y_mid, rect_h * 0.3)
        pt_sq1   = (sq1_x_left + sq1_side * 0.3,     y_mid, sq1_z_bot + sq1_side * 0.3)
        pt_sq2   = (sq2_x_left + sq2_side * 0.3,     y_mid, sq2_z_bot + sq2_side * 0.3)
        # Point in the notch (left of sq1, above rect) — should be OUTSIDE
        pt_notch = (sq1_x_left * 0.3,                y_mid, sq1_z_bot + sq1_side * 0.3)
    
        assert solid.isInside(pt_rect), \
            f"Point {pt_rect} inside rectangle region should be inside solid"
        assert solid.isInside(pt_sq1), \
            f"Point {pt_sq1} inside square1 region should be inside solid"
        assert solid.isInside(pt_sq2), \
            f"Point {pt_sq2} inside square2 region should be inside solid"
        assert not solid.isInside(pt_notch), \
            f"Point {pt_notch} in notch region should NOT be inside solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997040/gpt_generated.stl')
