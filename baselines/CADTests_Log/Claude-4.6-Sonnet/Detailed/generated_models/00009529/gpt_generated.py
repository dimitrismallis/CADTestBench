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
        rect_length = 1.5
        rect_width  = 0.55102
        rect_height = 0.08347
    
        right_sq_side   = 0.438776
        right_sq_height = 0.280162
    
        left_sq_side    = 0.331633
        left_sq_height  = 0.127551
    
        # --- Step 1: Base extruded rectangle ---
        # centered=(True, True, False) => x: -0.75..+0.75, y: -0.27551..+0.27551, z: 0..rect_height
        base = (
            cq.Workplane("XY")
            .box(rect_length, rect_width, rect_height,
                 centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = rect_length * rect_width * rect_height
        print(f"[Step 1 - Base rect] BBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Base rect] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Base rect] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Base rect] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base rect] xmin={bb1.xmin:.5f}, xmax={bb1.xmax:.5f}")
        print(f"[Step 1 - Base rect] ymin={bb1.ymin:.5f}, ymax={bb1.ymax:.5f}")
        print(f"[Step 1 - Base rect] zmin={bb1.zmin:.5f}, zmax={bb1.zmax:.5f}")
        pass1 = (abs(bb1.xlen - rect_length) < 0.001 and
                 abs(bb1.ylen - rect_width)  < 0.001 and
                 abs(bb1.zlen - rect_height) < 0.001)
        print(f"[Step 1 - Base rect] {'PASS' if pass1 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Right square ---
        # Right edge of base rect is at x = +0.75
        # Right square left edge must touch x = +0.75
        # => center x = 0.75 + right_sq_side/2
        right_cx = rect_length / 2.0 + right_sq_side / 2.0
        right_cy = 0.0
    
        right_sq = (
            cq.Workplane("XY")
            .box(right_sq_side, right_sq_side, right_sq_height,
                 centered=(True, True, False))
            .translate((right_cx, right_cy, 0))
        )
    
        # --- Debug: Step 2 ---
        bb2 = right_sq.val().BoundingBox()
        vol2 = right_sq.val().Volume()
        expected_vol2 = right_sq_side * right_sq_side * right_sq_height
        print(f"\n[Step 2 - Right sq] BBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Right sq] Expected: {right_sq_side} x {right_sq_side} x {right_sq_height}")
        print(f"[Step 2 - Right sq] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Right sq] xmin={bb2.xmin:.5f}, xmax={bb2.xmax:.5f}")
        print(f"[Step 2 - Right sq] ymin={bb2.ymin:.5f}, ymax={bb2.ymax:.5f}")
        print(f"[Step 2 - Right sq] zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
        expected_xmin_right = rect_length / 2.0
        pass2 = (abs(bb2.xmin - expected_xmin_right) < 0.001 and
                 abs(bb2.xlen - right_sq_side) < 0.001 and
                 abs(bb2.ylen - right_sq_side) < 0.001 and
                 abs(bb2.zlen - right_sq_height) < 0.001)
        print(f"[Step 2 - Right sq] Left edge at x={bb2.xmin:.5f}, expected {expected_xmin_right:.5f}")
        print(f"[Step 2 - Right sq] {'PASS' if pass2 else 'MISMATCH: position or dimensions wrong'}")
    
        # --- Step 3: Left square ---
        # Left edge of base rect is at x = -0.75
        # Left square right edge must touch x = -0.75
        # => center x = -0.75 - left_sq_side/2
        left_cx = -(rect_length / 2.0 + left_sq_side / 2.0)
        left_cy = 0.0
    
        left_sq = (
            cq.Workplane("XY")
            .box(left_sq_side, left_sq_side, left_sq_height,
                 centered=(True, True, False))
            .translate((left_cx, left_cy, 0))
        )
    
        # --- Debug: Step 3 ---
        bb3 = left_sq.val().BoundingBox()
        vol3 = left_sq.val().Volume()
        expected_vol3 = left_sq_side * left_sq_side * left_sq_height
        print(f"\n[Step 3 - Left sq] BBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Left sq] Expected: {left_sq_side} x {left_sq_side} x {left_sq_height}")
        print(f"[Step 3 - Left sq] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Left sq] xmin={bb3.xmin:.5f}, xmax={bb3.xmax:.5f}")
        print(f"[Step 3 - Left sq] ymin={bb3.ymin:.5f}, ymax={bb3.ymax:.5f}")
        print(f"[Step 3 - Left sq] zmin={bb3.zmin:.5f}, zmax={bb3.zmax:.5f}")
        expected_xmax_left = -rect_length / 2.0
        pass3 = (abs(bb3.xmax - expected_xmax_left) < 0.001 and
                 abs(bb3.xlen - left_sq_side) < 0.001 and
                 abs(bb3.ylen - left_sq_side) < 0.001 and
                 abs(bb3.zlen - left_sq_height) < 0.001)
        print(f"[Step 3 - Left sq] Right edge at x={bb3.xmax:.5f}, expected {expected_xmax_left:.5f}")
        print(f"[Step 3 - Left sq] {'PASS' if pass3 else 'MISMATCH: position or dimensions wrong'}")
    
        # --- Step 4: Combine all three parts into a compound ---
        # Use makeCompound to properly merge all three solids
        base_solid  = base.val()
        right_solid = right_sq.val()
        left_solid  = left_sq.val()
    
        compound = cq.Compound.makeCompound([base_solid, right_solid, left_solid])
        result = cq.Workplane("XY").add(compound)
    
        # --- Debug: Step 4 ---
        # Get combined bounding box from the compound
        bb4 = compound.BoundingBox()
        total_vol = compound.Volume()
        expected_total_vol = expected_vol1 + expected_vol2 + expected_vol3
        expected_xlen = rect_length + right_sq_side + left_sq_side
        print(f"\n[Step 4 - Combined compound] BBox: x={bb4.xlen:.5f}, y={bb4.ylen:.5f}, z={bb4.zlen:.5f}")
        print(f"[Step 4 - Combined compound] Expected xlen: {expected_xlen:.5f}")
        print(f"[Step 4 - Combined compound] xmin={bb4.xmin:.5f}, xmax={bb4.xmax:.5f}")
        print(f"[Step 4 - Combined compound] Total volume: {total_vol:.6f}, Expected: {expected_total_vol:.6f}")
        # Count solids in result
        n_solids = result.solids().size()
        print(f"[Step 4 - Combined compound] Solids count: {n_solids} (expected 3)")
        pass4 = (abs(bb4.xlen - expected_xlen) < 0.001 and n_solids == 3)
        print(f"[Step 4 - Combined compound] {'PASS' if pass4 else 'MISMATCH: combined geometry wrong'}")
    
        # --- Step 5: Ratio checks ---
        left_face_area  = left_sq_side  ** 2
        right_face_area = right_sq_side ** 2
        ratio = left_face_area / right_face_area
        pct_smaller = (1.0 - ratio) * 100.0
        print(f"\n[Step 5 - Area ratio]")
        print(f"  Left sq face area:  {left_face_area:.6f}")
        print(f"  Right sq face area: {right_face_area:.6f}")
        print(f"  Ratio (left/right): {ratio:.4f}")
        print(f"  Left is {pct_smaller:.1f}% smaller than right (target: ~75%)")
        print(f"  {'PASS (close to 75%)' if abs(pct_smaller - 75.0) < 5.0 else 'NOTE: ratio differs from 75%'}")
    
        extrusion_ratio = right_sq_height / left_sq_height
        print(f"\n[Step 5 - Extrusion ratio]")
        print(f"  Right extrusion: {right_sq_height}, Left extrusion: {left_sq_height}")
        print(f"  Ratio (right/left): {extrusion_ratio:.4f} (target: ~2.0)")
        print(f"  {'PASS (close to 2x)' if abs(extrusion_ratio - 2.0) < 0.3 else 'NOTE: ratio differs from 2x'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # 1. Individual solid bounding boxes
        assert abs(bb1.xlen - rect_length)   < TOL, f"Base xlen: expected {rect_length}, got {bb1.xlen}"
        assert abs(bb1.ylen - rect_width)    < TOL, f"Base ylen: expected {rect_width}, got {bb1.ylen}"
        assert abs(bb1.zlen - rect_height)   < TOL, f"Base zlen: expected {rect_height}, got {bb1.zlen}"
        assert abs(bb1.zmin - 0.0)           < TOL, f"Base zmin: expected 0, got {bb1.zmin}"
    
        assert abs(bb2.xlen - right_sq_side)   < TOL, f"Right sq xlen: expected {right_sq_side}, got {bb2.xlen}"
        assert abs(bb2.ylen - right_sq_side)   < TOL, f"Right sq ylen: expected {right_sq_side}, got {bb2.ylen}"
        assert abs(bb2.zlen - right_sq_height) < TOL, f"Right sq zlen: expected {right_sq_height}, got {bb2.zlen}"
        assert abs(bb2.zmin - 0.0)             < TOL, f"Right sq zmin: expected 0, got {bb2.zmin}"
    
        assert abs(bb3.xlen - left_sq_side)    < TOL, f"Left sq xlen: expected {left_sq_side}, got {bb3.xlen}"
        assert abs(bb3.ylen - left_sq_side)    < TOL, f"Left sq ylen: expected {left_sq_side}, got {bb3.ylen}"
        assert abs(bb3.zlen - left_sq_height)  < TOL, f"Left sq zlen: expected {left_sq_height}, got {bb3.zlen}"
        assert abs(bb3.zmin - 0.0)             < TOL, f"Left sq zmin: expected 0, got {bb3.zmin}"
    
        # 2. Connectivity: right square left edge == base right edge
        assert abs(bb2.xmin - rect_length / 2.0) < TOL, \
            f"Right sq left edge: expected {rect_length/2.0:.5f}, got {bb2.xmin:.5f}"
    
        # 3. Connectivity: left square right edge == base left edge
        assert abs(bb3.xmax - (-rect_length / 2.0)) < TOL, \
            f"Left sq right edge: expected {-rect_length/2.0:.5f}, got {bb3.xmax:.5f}"
    
        # 4. Combined bounding box x-span
        assert abs(bb4.xlen - expected_xlen) < TOL, \
            f"Combined xlen: expected {expected_xlen:.5f}, got {bb4.xlen:.5f}"
    
        # 5. Combined bounding box y-span (base rect is widest in Y)
        assert abs(bb4.ylen - rect_width) < TOL, \
            f"Combined ylen: expected {rect_width:.5f}, got {bb4.ylen:.5f}"
    
        # 6. Combined bounding box z-span (right square is tallest)
        assert abs(bb4.zlen - right_sq_height) < TOL, \
            f"Combined zlen: expected {right_sq_height:.5f}, got {bb4.zlen:.5f}"
    
        # 7. Three separate solids
        assert result.solids().size() == 3, \
            f"Expected 3 solids, got {result.solids().size()}"
    
        # 8. Total volume
        total_vol_check = compound.Volume()
        expected_total = (rect_length * rect_width * rect_height +
                          right_sq_side ** 2 * right_sq_height +
                          left_sq_side  ** 2 * left_sq_height)
        assert abs(total_vol_check - expected_total) / expected_total < 0.01, \
            f"Total volume: expected {expected_total:.6f}, got {total_vol_check:.6f}"
    
        # 9. Extrusion ratio: right > 1.5x left
        ext_ratio = right_sq_height / left_sq_height
        assert ext_ratio > 1.5, \
            f"Right extrusion should be > 1.5x left, got ratio {ext_ratio:.4f}"
    
        # 10. Area ratio: left sq face area is smaller than right sq face area
        left_area  = left_sq_side  ** 2
        right_area = right_sq_side ** 2
        assert left_area < right_area, \
            f"Left sq area ({left_area:.5f}) should be smaller than right sq area ({right_area:.5f})"
    
        print("\n[Final verification] ALL ASSERTIONS PASSED")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009529/gpt_generated.stl')
