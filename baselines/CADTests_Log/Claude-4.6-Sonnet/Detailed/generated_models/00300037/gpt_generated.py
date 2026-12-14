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
        u_width = 0.75
        u_height = 0.199115
        extrude_h = 0.165929
        sq_width = 0.126106    # square width in X
        sq_height = 0.225664   # square height in Y
    
        # The U-shape: outer 0.75 x 0.199115, open at top
        # Leg width = sq_width so squares align with legs
        # Bottom bar height: small, just enough to connect the legs
        # Since sq_height > u_height, squares extend BELOW the U bottom
        # "slightly overlaps bottom corner" = square overlaps the bottom portion of the U leg
    
        # Let's define overlap amount: how much of the square overlaps into the U
        # The square bottom aligns with U bottom, square extends upward by sq_height
        # Since sq_height (0.225664) > u_height (0.199115), square top is above U top
        # Overlap in Y = u_height (entire U height is within square height)
        # That's too much overlap. 
    
        # Alternative: square top aligns with U bottom, square hangs below
        # Then overlap = 0 (no overlap). That contradicts "slightly overlaps".
    
        # Best interpretation: square is positioned so it slightly overlaps the U corner
        # Square bottom is slightly above U bottom (small overlap in Y at the corner)
        # OR: square extends slightly above U bottom into the leg
    
        # Let's use: square bottom = U bottom - (sq_height - small_overlap)
        # where small_overlap = amount the square overlaps into the U leg in Y direction
        # small_overlap ~ bottom_bar height so the square overlaps the bottom bar
    
        # Simplest correct interpretation:
        # - U has legs of width sq_width and a bottom bar
        # - Squares are placed flush with outer edges of U (same X range as legs)
        # - Squares extend BELOW the U (their top is at U bottom + small overlap)
        # - "slightly overlaps" = square top is slightly above U bottom
    
        # Let overlap_y = small overlap amount in Y
        overlap_y = 0.02  # squares overlap 0.02 units into the U bottom
    
        # Square Y range: from (U_bottom - sq_height + overlap_y) to (U_bottom + overlap_y)
        # = from (-half_h - sq_height + overlap_y) to (-half_h + overlap_y)
    
        # Bottom bar of U: height = overlap_y (so squares overlap exactly the bottom bar)
        bottom_bar = overlap_y  # = 0.02
    
        half_w = u_width / 2      # 0.375
        half_h = u_height / 2     # 0.099558
        inner_width = u_width - 2 * sq_width  # 0.497788
    
        # U-shape vertices (centered at origin, CCW):
        # Outer rect: (-half_w,-half_h) to (half_w, half_h)
        # Inner cutout: from x=(-half_w+sq_width) to (half_w-sq_width)
        #               from y=(-half_h+bottom_bar) to half_h (open top)
        u_pts = [
            (-half_w,              -half_h),               # BL outer
            ( half_w,              -half_h),               # BR outer
            ( half_w,               half_h),               # TR outer
            ( half_w - sq_width,    half_h),               # TR inner
            ( half_w - sq_width,   -half_h + bottom_bar),  # inner right above bar
            (-half_w + sq_width,   -half_h + bottom_bar),  # inner left above bar
            (-half_w + sq_width,    half_h),               # TL inner
            (-half_w,               half_h),               # TL outer
            (-half_w,              -half_h),               # close
        ]
    
        print(f"[Params] U: {u_width} x {u_height}, extrude: {extrude_h}")
        print(f"[Params] sq: {sq_width} x {sq_height}")
        print(f"[Params] half_w={half_w:.6f}, half_h={half_h:.6f}")
        print(f"[Params] bottom_bar={bottom_bar}, overlap_y={overlap_y}")
        print(f"[Params] inner_width={inner_width:.6f}")
        print(f"[Params] U pts: {u_pts}")
    
        # --- Step 1: Create U-shaped profile and extrude ---
        u_shape = (
            cq.Workplane("XY")
            .polyline(u_pts)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 1 ---
        bb1 = u_shape.val().BoundingBox()
        vol1 = u_shape.val().Volume()
        outer_vol = u_width * u_height * extrude_h
        inner_vol = inner_width * (u_height - bottom_bar) * extrude_h
        expected_vol1 = outer_vol - inner_vol
        print(f"\n[Step 1 - U-shape] BoundingBox: x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f}")
        print(f"[Step 1 - U-shape] Expected BB: {u_width:.6f} x {u_height:.6f} x {extrude_h:.6f}")
        print(f"[Step 1 - U-shape] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - U-shape] Faces: {u_shape.faces().size()}")
        print(f"[Step 1 - U-shape] xmin={bb1.xmin:.6f}, xmax={bb1.xmax:.6f}")
        print(f"[Step 1 - U-shape] ymin={bb1.ymin:.6f}, ymax={bb1.ymax:.6f}")
        print(f"[Step 1 - U-shape] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f}")
        print(f"[Step 1 - U-shape] BB X: {'PASS' if abs(bb1.xlen - u_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - U-shape] BB Y: {'PASS' if abs(bb1.ylen - u_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - U-shape] BB Z: {'PASS' if abs(bb1.zlen - extrude_h) < 0.001 else 'MISMATCH'}")
        print(f"[Step 1 - U-shape] Vol: {'PASS' if abs(vol1 - expected_vol1) < 0.0001 else 'MISMATCH'}")
    
        # --- Step 2: Create left square ---
        # Square overlaps bottom-left corner of U:
        # X: flush with left outer edge of U → [−half_w, −half_w + sq_width]
        # Y: extends below U, with overlap_y into U bottom bar
        #    square top = -half_h + overlap_y (slightly inside U)
        #    square bottom = -half_h + overlap_y - sq_height
        lsq_x0 = -half_w
        lsq_x1 = -half_w + sq_width
        lsq_y1 = -half_h + overlap_y          # top of square (slightly inside U)
        lsq_y0 = lsq_y1 - sq_height           # bottom of square (hangs below U)
    
        print(f"\n[Step 2 - Left square]")
        print(f"  X range: [{lsq_x0:.6f}, {lsq_x1:.6f}] (width={lsq_x1-lsq_x0:.6f})")
        print(f"  Y range: [{lsq_y0:.6f}, {lsq_y1:.6f}] (height={lsq_y1-lsq_y0:.6f})")
        print(f"  Overlap with U in Y: {overlap_y:.6f} (square top at {lsq_y1:.6f}, U bottom at {-half_h:.6f})")
    
        left_sq_pts = [
            (lsq_x0, lsq_y0),
            (lsq_x1, lsq_y0),
            (lsq_x1, lsq_y1),
            (lsq_x0, lsq_y1),
            (lsq_x0, lsq_y0),
        ]
    
        left_sq = (
            cq.Workplane("XY")
            .polyline(left_sq_pts)
            .close()
            .extrude(extrude_h)
        )
    
        bb_lsq = left_sq.val().BoundingBox()
        vol_lsq = left_sq.val().Volume()
        expected_vol_lsq = sq_width * sq_height * extrude_h
        print(f"[Step 2 - Left square] BB: x={bb_lsq.xlen:.6f}, y={bb_lsq.ylen:.6f}, z={bb_lsq.zlen:.6f}")
        print(f"[Step 2 - Left square] xmin={bb_lsq.xmin:.6f}, xmax={bb_lsq.xmax:.6f}")
        print(f"[Step 2 - Left square] ymin={bb_lsq.ymin:.6f}, ymax={bb_lsq.ymax:.6f}")
        print(f"[Step 2 - Left square] Volume: {vol_lsq:.6f}, Expected: {expected_vol_lsq:.6f}")
        print(f"[Step 2 - Left square] BB X: {'PASS' if abs(bb_lsq.xlen - sq_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Left square] BB Y: {'PASS' if abs(bb_lsq.ylen - sq_height) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Left square] Vol: {'PASS' if abs(vol_lsq - expected_vol_lsq) < 0.0001 else 'MISMATCH'}")
    
        # --- Step 3: Create right square (mirror of left) ---
        rsq_x0 = half_w - sq_width
        rsq_x1 = half_w
        rsq_y1 = -half_h + overlap_y
        rsq_y0 = rsq_y1 - sq_height
    
        print(f"\n[Step 3 - Right square]")
        print(f"  X range: [{rsq_x0:.6f}, {rsq_x1:.6f}]")
        print(f"  Y range: [{rsq_y0:.6f}, {rsq_y1:.6f}]")
    
        right_sq_pts = [
            (rsq_x0, rsq_y0),
            (rsq_x1, rsq_y0),
            (rsq_x1, rsq_y1),
            (rsq_x0, rsq_y1),
            (rsq_x0, rsq_y0),
        ]
    
        right_sq = (
            cq.Workplane("XY")
            .polyline(right_sq_pts)
            .close()
            .extrude(extrude_h)
        )
    
        bb_rsq = right_sq.val().BoundingBox()
        vol_rsq = right_sq.val().Volume()
        print(f"[Step 3 - Right square] BB: x={bb_rsq.xlen:.6f}, y={bb_rsq.ylen:.6f}, z={bb_rsq.zlen:.6f}")
        print(f"[Step 3 - Right square] xmin={bb_rsq.xmin:.6f}, xmax={bb_rsq.xmax:.6f}")
        print(f"[Step 3 - Right square] ymin={bb_rsq.ymin:.6f}, ymax={bb_rsq.ymax:.6f}")
        print(f"[Step 3 - Right square] Volume: {vol_rsq:.6f}")
        print(f"[Step 3 - Right square] BB X: {'PASS' if abs(bb_rsq.xlen - sq_width) < 0.001 else 'MISMATCH'}")
        print(f"[Step 3 - Right square] BB Y: {'PASS' if abs(bb_rsq.ylen - sq_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 4: Union all three parts ---
        result = u_shape.union(left_sq).union(right_sq)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
    
        # Expected bounding box after union:
        # X: -half_w to +half_w → xlen = u_width = 0.75
        # Y: lsq_y0 to half_h (U top is higher than square top)
        #    ymin = lsq_y0 = -half_h + overlap_y - sq_height
        #    ymax = half_h (U top)
        expected_ymin = lsq_y0   # = -half_h + overlap_y - sq_height
        expected_ymax = half_h   # U top
        expected_ylen = expected_ymax - expected_ymin
        expected_xlen = u_width
        expected_zlen = extrude_h
    
        # Overlap volume: each square overlaps U in region:
        # X: sq_width wide, Y: overlap_y tall, Z: extrude_h
        # But only the bottom bar of U is solid in that region
        # Bottom bar: x full width, y = bottom_bar = overlap_y, z = extrude_h
        # Left square overlap with U bottom bar:
        # X: sq_width, Y: overlap_y (= bottom_bar), Z: extrude_h
        overlap_vol_per_sq = sq_width * overlap_y * extrude_h
        expected_vol4 = vol1 + vol_lsq + vol_rsq - 2 * overlap_vol_per_sq
    
        print(f"\n[Step 4 - Union] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Union] xmin={bb4.xmin:.6f}, xmax={bb4.xmax:.6f}")
        print(f"[Step 4 - Union] ymin={bb4.ymin:.6f}, ymax={bb4.ymax:.6f}")
        print(f"[Step 4 - Union] zmin={bb4.zmin:.6f}, zmax={bb4.zmax:.6f}")
        print(f"[Step 4 - Union] Volume: {vol4:.6f}, Expected: {expected_vol4:.6f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Expected X: {expected_xlen:.6f}: {'PASS' if abs(bb4.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - Union] Expected Y: {expected_ylen:.6f}: {'PASS' if abs(bb4.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - Union] Expected Z: {expected_zlen:.6f}: {'PASS' if abs(bb4.zlen - expected_zlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - Union] Expected ymin: {expected_ymin:.6f}: {'PASS' if abs(bb4.ymin - expected_ymin) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - Union] Expected ymax: {expected_ymax:.6f}: {'PASS' if abs(bb4.ymax - expected_ymax) < 0.001 else 'MISMATCH'}")
        sum_vol = vol1 + vol_lsq + vol_rsq
        print(f"[Step 4 - Union] Sum of parts: {sum_vol:.6f}, Union: {vol4:.6f}")
        print(f"[Step 4 - Union] Union < Sum: {'PASS' if vol4 < sum_vol else 'MISMATCH (no overlap?)'}")
        print(f"[Step 4 - Union] Vol match: {'PASS' if abs(vol4 - expected_vol4) < 0.0005 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # X extent = full U width (squares flush with U outer edges)
        assert abs(bb.xlen - u_width) < TOL, \
            f"X extent: expected {u_width:.6f}, got {bb.xlen:.6f}"
    
        # Z extent = extrude height
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z extent: expected {extrude_h:.6f}, got {bb.zlen:.6f}"
    
        # Z starts at 0
        assert abs(bb.zmin) < TOL, \
            f"Z min should be ~0, got {bb.zmin:.6f}"
        assert abs(bb.zmax - extrude_h) < TOL, \
            f"Z max should be ~{extrude_h:.6f}, got {bb.zmax:.6f}"
    
        # Y: top = U top = half_h, bottom = square bottom = lsq_y0
        assert abs(bb.ymax - half_h) < TOL, \
            f"Y max should be ~{half_h:.6f} (U top), got {bb.ymax:.6f}"
        assert abs(bb.ymin - lsq_y0) < TOL, \
            f"Y min should be ~{lsq_y0:.6f} (square bottom), got {bb.ymin:.6f}"
        assert abs(bb.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen:.6f}, got {bb.ylen:.6f}"
    
        # X symmetric about 0
        assert abs(bb.xmin - (-half_w)) < TOL, \
            f"X min: expected {-half_w:.6f}, got {bb.xmin:.6f}"
        assert abs(bb.xmax - half_w) < TOL, \
            f"X max: expected {half_w:.6f}, got {bb.xmax:.6f}"
    
        # Volume: positive, less than sum of parts (overlap exists), greater than U alone
        assert vol > 0, f"Volume should be positive, got {vol:.6f}"
        assert vol < vol1 + vol_lsq + vol_rsq, \
            f"Union volume {vol:.6f} should be < sum {vol1+vol_lsq+vol_rsq:.6f}"
        assert vol > vol1, \
            f"Union volume {vol:.6f} should be > U alone {vol1:.6f}"
    
        # Symmetry: object symmetric about X=0
        center = result.val().CenterOfBoundBox()
        assert abs(center.x) < TOL, \
            f"Object should be symmetric about X=0, center.x={center.x:.6f}"
    
        # Face count: complex shape should have many faces
        face_count = result.faces().size()
        assert face_count > 10, \
            f"Face count should be > 10 for complex union shape, got {face_count}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] BoundingBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"[Final] Volume: {vol:.6f}")
        print(f"[Final] Faces: {face_count}")
        print(f"[Final] U top at y={bb.ymax:.6f}, Square bottom at y={bb.ymin:.6f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00300037/gpt_generated.stl')
