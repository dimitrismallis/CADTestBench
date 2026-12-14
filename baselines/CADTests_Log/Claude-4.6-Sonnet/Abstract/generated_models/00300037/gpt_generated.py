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
        # U-shape outer dimensions
        u_width = 60.0    # total width in X
        u_depth = 40.0    # total depth in Y
        u_height = 20.0   # extrusion height in Z
    
        # U-shape notch (cut from top)
        notch_width = 30.0   # notch width in X (centered)
        notch_depth = 25.0   # notch depth in Y (from top)
    
        # Arm width = (u_width - notch_width) / 2 = 15
        arm_width = (u_width - notch_width) / 2.0   # 15mm
        # Bottom bar height = u_depth - notch_depth = 15
        bar_height = u_depth - notch_depth           # 15mm
    
        # Square dimensions
        sq_size = 15.0
        overlap = 5.0   # how much the square overlaps the U corner
    
        # U occupies: x in [-30, 30], y in [-20, 20]
        # Bottom-left corner of U: (-30, -20)
        # Bottom-right corner of U: (30, -20)
    
        # Left square: overlaps bottom-left corner by 5mm
        # Square spans x: [-30-sq_size+overlap, -30+overlap] = [-40, -25]
        # Square spans y: [-20-sq_size+overlap, -20+overlap] = [-30, -15]
        # Center of left square: (-32.5, -22.5)
        left_sq_cx = -(u_width/2) - sq_size/2 + overlap   # -30 - 7.5 + 5 = -32.5
        left_sq_cy = -(u_depth/2) - sq_size/2 + overlap   # -20 - 7.5 + 5 = -22.5
    
        # Right square: overlaps bottom-right corner by 5mm
        right_sq_cx = (u_width/2) + sq_size/2 - overlap   # 30 + 7.5 - 5 = 32.5
        right_sq_cy = -(u_depth/2) - sq_size/2 + overlap  # -20 - 7.5 + 5 = -22.5
    
        print(f"[Params] U: {u_width}x{u_depth}x{u_height}, arm_width={arm_width}, bar_height={bar_height}")
        print(f"[Params] Left square center: ({left_sq_cx}, {left_sq_cy}), size={sq_size}")
        print(f"[Params] Right square center: ({right_sq_cx}, {right_sq_cy}), size={sq_size}")
    
        # --- Step 1: Create U-shaped profile using Sketch API ---
        # U-shape: outer rect minus notch from top
        # Outer rect: x in [-30,30], y in [-20,20]
        # Notch: x in [-15,15], y in [-5,20] (top 25mm, centered)
        # We'll build the U profile as a closed wire using lineTo
    
        # U-shape vertices (going clockwise from bottom-left):
        # (-30, -20) -> (30, -20) -> (30, 20) -> (15, 20) -> (15, -5) -> (-15, -5) -> (-15, 20) -> (-30, 20) -> (-30, -20)
        # Note: notch top is at y=20 (top of U), notch bottom is at y = 20 - 25 = -5
        notch_bottom_y = u_depth/2 - notch_depth  # 20 - 25 = -5
    
        u_shape = (
            cq.Workplane("XY")
            .moveTo(-u_width/2, -u_depth/2)
            .lineTo( u_width/2, -u_depth/2)
            .lineTo( u_width/2,  u_depth/2)
            .lineTo( notch_width/2,  u_depth/2)
            .lineTo( notch_width/2,  notch_bottom_y)
            .lineTo(-notch_width/2,  notch_bottom_y)
            .lineTo(-notch_width/2,  u_depth/2)
            .lineTo(-u_width/2,  u_depth/2)
            .close()
            .extrude(u_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = u_shape.val().BoundingBox()
        vol1 = u_shape.val().Volume()
        # Expected volume: outer rect - notch = (60*40 - 30*25) * 20 = (2400 - 750) * 20 = 33000
        expected_vol1 = (u_width * u_depth - notch_width * notch_depth) * u_height
        print(f"\n[Step 1 - U-shape] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - U-shape] Expected BB: {u_width} x {u_depth} x {u_height}")
        print(f"[Step 1 - U-shape] Volume: {vol1:.2f}, Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - U-shape] Faces: {u_shape.faces().size()}")
        print(f"[Step 1 - U-shape] BB PASS: {abs(bb1.xlen - u_width) < 0.1 and abs(bb1.ylen - u_depth) < 0.1 and abs(bb1.zlen - u_height) < 0.1}")
        print(f"[Step 1 - U-shape] Vol PASS: {abs(vol1 - expected_vol1) < 1.0}")
    
        # --- Step 2: Create left square and extrude ---
        left_sq = (
            cq.Workplane("XY")
            .center(left_sq_cx, left_sq_cy)
            .rect(sq_size, sq_size)
            .extrude(u_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = left_sq.val().BoundingBox()
        vol2 = left_sq.val().Volume()
        expected_vol2 = sq_size * sq_size * u_height
        print(f"\n[Step 2 - Left Square] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Left Square] Expected BB: {sq_size} x {sq_size} x {u_height}")
        print(f"[Step 2 - Left Square] Volume: {vol2:.2f}, Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Left Square] Center: ({bb2.xmin + bb2.xlen/2:.2f}, {bb2.ymin + bb2.ylen/2:.2f})")
        print(f"[Step 2 - Left Square] Expected Center: ({left_sq_cx:.2f}, {left_sq_cy:.2f})")
        print(f"[Step 2 - Left Square] BB PASS: {abs(bb2.xlen - sq_size) < 0.1 and abs(bb2.ylen - sq_size) < 0.1 and abs(bb2.zlen - u_height) < 0.1}")
    
        # --- Step 3: Create right square and extrude ---
        right_sq = (
            cq.Workplane("XY")
            .center(right_sq_cx, right_sq_cy)
            .rect(sq_size, sq_size)
            .extrude(u_height)
        )
    
        # --- Debug: Step 3 ---
        bb3 = right_sq.val().BoundingBox()
        vol3 = right_sq.val().Volume()
        expected_vol3 = sq_size * sq_size * u_height
        print(f"\n[Step 3 - Right Square] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Right Square] Expected BB: {sq_size} x {sq_size} x {u_height}")
        print(f"[Step 3 - Right Square] Volume: {vol3:.2f}, Expected: {expected_vol3:.2f}")
        print(f"[Step 3 - Right Square] Center: ({bb3.xmin + bb3.xlen/2:.2f}, {bb3.ymin + bb3.ylen/2:.2f})")
        print(f"[Step 3 - Right Square] Expected Center: ({right_sq_cx:.2f}, {right_sq_cy:.2f})")
        print(f"[Step 3 - Right Square] BB PASS: {abs(bb3.xlen - sq_size) < 0.1 and abs(bb3.ylen - sq_size) < 0.1 and abs(bb3.zlen - u_height) < 0.1}")
    
        # --- Step 4: Union all three shapes ---
        result = u_shape.union(left_sq).union(right_sq)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
    
        # Overlap volumes:
        # Left square overlaps U at bottom-left corner
        # Left sq: x in [-40, -25], y in [-30, -15]
        # U bottom-left arm: x in [-30, -15], y in [-20, -5] (arm region)
        # Actually U occupies: x in [-30,-15] for left arm, y in [-20, 20]
        # And bottom bar: x in [-30,30], y in [-20,-5]
        # Left sq: x in [-40,-25], y in [-30,-15]
        # Overlap with U: x in [-30,-25], y in [-20,-15] → 5x5 = 25 area, vol = 25*20 = 500
        overlap_left_x = min(-u_width/2 + overlap, -notch_width/2) - (-u_width/2)  # 5mm
        overlap_left_y = overlap  # 5mm
        overlap_vol_left = overlap_left_x * overlap_left_y * u_height  # 5*5*20 = 500
    
        # Right sq: x in [25, 40], y in [-30, -15]
        # U right arm: x in [15, 30], y in [-20, 20]
        # Overlap: x in [25,30], y in [-20,-15] → 5x5 = 25 area, vol = 500
        overlap_vol_right = overlap * overlap * u_height  # 500
    
        expected_vol4 = expected_vol1 + expected_vol2 + expected_vol3 - overlap_vol_left - overlap_vol_right
    
        print(f"\n[Step 4 - Union] BoundingBox: x={bb4.xlen:.2f}, y={bb4.ylen:.2f}, z={bb4.zlen:.2f}")
        print(f"[Step 4 - Union] Volume: {vol4:.2f}, Expected approx: {expected_vol4:.2f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Solids: {result.solids().size()}")
    
        # Expected bounding box of union:
        # x: from left_sq_cx - sq_size/2 = -32.5 - 7.5 = -40 to right_sq_cx + sq_size/2 = 32.5 + 7.5 = 40
        # y: from left_sq_cy - sq_size/2 = -22.5 - 7.5 = -30 to u_depth/2 = 20
        # z: 0 to 20
        expected_xlen = 2 * (u_width/2 + sq_size - overlap)  # 2*(30+15-5) = 80
        expected_ylen = u_depth/2 + sq_size - overlap + u_depth/2  # 20 + 10 + 20 = 50
        # Actually: ymin = left_sq_cy - sq_size/2 = -22.5 - 7.5 = -30, ymax = 20
        # ylen = 20 - (-30) = 50
        print(f"[Step 4 - Union] Expected BB: x={expected_xlen:.1f}, y={expected_ylen:.1f}, z={u_height:.1f}")
        print(f"[Step 4 - Union] BB PASS: {abs(bb4.xlen - expected_xlen) < 0.5 and abs(bb4.ylen - expected_ylen) < 0.5 and abs(bb4.zlen - u_height) < 0.1}")
    
        # --- Final object verification ---
        TOL = 0.5
    
        # Bounding box checks
        assert abs(bb4.xlen - 80.0) < TOL, f"X extent: expected 80.0, got {bb4.xlen:.3f}"
        assert abs(bb4.ylen - 50.0) < TOL, f"Y extent: expected 50.0, got {bb4.ylen:.3f}"
        assert abs(bb4.zlen - u_height) < TOL, f"Z extent: expected {u_height}, got {bb4.zlen:.3f}"
    
        # Z bounds: base at 0, top at u_height
        assert abs(bb4.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb4.zmin:.3f}"
        assert abs(bb4.zmax - u_height) < TOL, f"Z max: expected {u_height}, got {bb4.zmax:.3f}"
    
        # X bounds: -40 to 40
        assert abs(bb4.xmin - (-40.0)) < TOL, f"X min: expected -40.0, got {bb4.xmin:.3f}"
        assert abs(bb4.xmax - 40.0) < TOL, f"X max: expected 40.0, got {bb4.xmax:.3f}"
    
        # Y bounds: -30 to 20
        assert abs(bb4.ymin - (-30.0)) < TOL, f"Y min: expected -30.0, got {bb4.ymin:.3f}"
        assert abs(bb4.ymax - 20.0) < TOL, f"Y max: expected 20.0, got {bb4.ymax:.3f}"
    
        # Volume check: union of three overlapping solids
        # U vol = 33000, each sq vol = 4500, overlap each = 500
        # Total = 33000 + 4500 + 4500 - 500 - 500 = 41000
        expected_total_vol = expected_vol1 + 2 * expected_vol2 - 2 * overlap * overlap * u_height
        assert abs(vol4 - expected_total_vol) < 200, f"Volume: expected ~{expected_total_vol:.1f}, got {vol4:.1f}"
    
        # Single solid (all unioned)
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # The notch (interior void) should be accessible - check a point inside the notch is NOT inside the solid
        notch_interior_point = (0, 10, 10)  # inside the notch opening
        is_inside_notch = result.val().isInside(notch_interior_point)
        assert not is_inside_notch, f"Point {notch_interior_point} should be OUTSIDE (in notch), but isInside={is_inside_notch}"
    
        # Check a point inside the U bottom bar IS inside the solid
        bottom_bar_point = (0, -15, 10)  # inside the bottom bar of U
        is_inside_bar = result.val().isInside(bottom_bar_point)
        assert is_inside_bar, f"Point {bottom_bar_point} should be INSIDE (bottom bar), but isInside={is_inside_bar}"
    
        # Check a point inside the left square IS inside the solid
        left_sq_point = (left_sq_cx - 3, left_sq_cy, 10)  # inside left square, away from U
        is_inside_left = result.val().isInside(left_sq_point)
        assert is_inside_left, f"Point {left_sq_point} should be INSIDE (left square), but isInside={is_inside_left}"
    
        # Check a point inside the right square IS inside the solid
        right_sq_point = (right_sq_cx + 3, right_sq_cy, 10)  # inside right square, away from U
        is_inside_right = result.val().isInside(right_sq_point)
        assert is_inside_right, f"Point {right_sq_point} should be INSIDE (right square), but isInside={is_inside_right}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Object: {bb4.xlen:.1f} x {bb4.ylen:.1f} x {bb4.zlen:.1f} mm")
        print(f"[Final Verification] Volume: {vol4:.1f} mm³")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00300037/gpt_generated.stl')
