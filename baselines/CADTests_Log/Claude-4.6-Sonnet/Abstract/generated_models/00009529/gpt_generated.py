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
        rect_length = 60.0
        rect_width  = 20.0
        rect_height = 10.0
    
        right_side   = 25.0
        right_height = 20.0
    
        # left area = 25% of right area → side = right_side * 0.5 = 12.5
        left_side   = right_side * 0.5
        left_height = right_height * 0.5  # = 10 (half of right extrusion)
    
        right_area = right_side ** 2   # 625
        left_area  = left_side  ** 2   # 156.25
        rect_area  = rect_length * rect_width  # 1200
    
        print(f"[Params] rect_area={rect_area}, right_area={right_area}, left_area={left_area}")
        print(f"[Params] left_area / right_area = {left_area/right_area:.4f} (expected 0.25 → 75% smaller)")
        print(f"[Params] right_area < rect_area: {right_area < rect_area}")
        print(f"[Params] left_area  < rect_area: {left_area  < rect_area}")
        print(f"[Params] right_height / left_height = {right_height/left_height:.2f} (expected 2.0)")
    
        # --- Step 1: Base extruded rectangle, centered in XY, sitting on XY plane ---
        base = cq.Workplane("XY").box(
            rect_length, rect_width, rect_height,
            centered=(True, True, False)
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = rect_length * rect_width * rect_height
        print(f"\n[Step 1 - Base rect] BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base rect] Expected: {rect_length} x {rect_width} x {rect_height}")
        print(f"[Step 1 - Base rect] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base rect] xmin={bb1.xmin:.2f}, xmax={bb1.xmax:.2f}")
        print(f"[Step 1 - Base rect] {'PASS' if abs(bb1.xlen-rect_length)<0.01 and abs(bb1.ylen-rect_width)<0.01 and abs(bb1.zlen-rect_height)<0.01 else 'MISMATCH'}")
    
        # --- Step 2: Right square, connected to right edge of rectangle ---
        # Rectangle right edge at x = +rect_length/2 = +30
        # Right square left face at x=+30, so center at x = 30 + right_side/2 = 42.5
        right_cx = rect_length / 2.0 + right_side / 2.0
    
        right_sq = cq.Workplane("XY").box(
            right_side, right_side, right_height,
            centered=(True, True, False)
        ).translate((right_cx, 0.0, 0.0))
    
        # --- Debug: Step 2 ---
        bb2 = right_sq.val().BoundingBox()
        vol2 = right_sq.val().Volume()
        expected_vol2 = right_side ** 2 * right_height
        print(f"\n[Step 2 - Right sq] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Right sq] Expected: {right_side} x {right_side} x {right_height}")
        print(f"[Step 2 - Right sq] Volume: {vol2:.2f} (expected {expected_vol2:.2f})")
        print(f"[Step 2 - Right sq] xmin={bb2.xmin:.2f} (expected {rect_length/2:.2f}), xmax={bb2.xmax:.2f}")
        print(f"[Step 2 - Right sq] {'PASS' if abs(bb2.xmin - rect_length/2) < 0.01 else 'MISMATCH: right sq not touching rect right edge'}")
    
        # --- Step 3: Left square, connected to left edge of rectangle ---
        # Rectangle left edge at x = -rect_length/2 = -30
        # Left square right face at x=-30, so center at x = -30 - left_side/2 = -36.25
        left_cx = -(rect_length / 2.0 + left_side / 2.0)
    
        left_sq = cq.Workplane("XY").box(
            left_side, left_side, left_height,
            centered=(True, True, False)
        ).translate((left_cx, 0.0, 0.0))
    
        # --- Debug: Step 3 ---
        bb3 = left_sq.val().BoundingBox()
        vol3 = left_sq.val().Volume()
        expected_vol3 = left_side ** 2 * left_height
        print(f"\n[Step 3 - Left sq] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Left sq] Expected: {left_side} x {left_side} x {left_height}")
        print(f"[Step 3 - Left sq] Volume: {vol3:.2f} (expected {expected_vol3:.2f})")
        print(f"[Step 3 - Left sq] xmax={bb3.xmax:.2f} (expected {-rect_length/2:.2f}), xmin={bb3.xmin:.2f}")
        print(f"[Step 3 - Left sq] {'PASS' if abs(bb3.xmax - (-rect_length/2)) < 0.01 else 'MISMATCH: left sq not touching rect left edge'}")
    
        # --- Step 4: Combine all three into a compound using makeCompound ---
        # Extract the solid Shape objects from each Workplane
        base_solid  = base.val()
        right_solid = right_sq.val()
        left_solid  = left_sq.val()
    
        compound = cq.Compound.makeCompound([base_solid, right_solid, left_solid])
        result = cq.Workplane("XY").newObject([compound])
    
        # --- Debug: Step 4 ---
        bb_all = result.val().BoundingBox()
        expected_xlen = rect_length + right_side + left_side  # 60+25+12.5 = 97.5
        expected_ylen = right_side   # largest y extent = right square = 25
        expected_zlen = right_height # tallest = right square = 20
        total_vol = result.val().Volume()
        expected_total_vol = expected_vol1 + expected_vol2 + expected_vol3
    
        print(f"\n[Step 4 - Combined] BBox: x={bb_all.xlen:.2f}, y={bb_all.ylen:.2f}, z={bb_all.zlen:.2f}")
        print(f"[Step 4 - Combined] Expected xlen={expected_xlen:.2f}, ylen={expected_ylen:.2f}, zlen={expected_zlen:.2f}")
        print(f"[Step 4 - Combined] Total volume: {total_vol:.2f} (expected {expected_total_vol:.2f})")
        print(f"[Step 4 - Combined] Solids on stack: {result.solids().size()}")
        print(f"[Step 4 - Combined] xmin={bb_all.xmin:.2f}, xmax={bb_all.xmax:.2f}")
        print(f"[Step 4 - Combined] {'PASS' if abs(bb_all.xlen - expected_xlen) < 0.1 else 'MISMATCH: xlen'}")
        print(f"[Step 4 - Combined] {'PASS' if abs(bb_all.ylen - expected_ylen) < 0.1 else 'MISMATCH: ylen'}")
        print(f"[Step 4 - Combined] {'PASS' if abs(bb_all.zlen - expected_zlen) < 0.1 else 'MISMATCH: zlen'}")
        print(f"[Step 4 - Combined] {'PASS' if abs(total_vol - expected_total_vol) < 0.1 else 'MISMATCH: volume'}")
    
        # --- Final object verification ---
        TOL = 0.05
    
        # 1. Rectangle length ≈ 3× width
        assert abs(rect_length / rect_width - 3.0) < 0.01, \
            f"Rectangle length/width ratio: expected ~3, got {rect_length/rect_width}"
    
        # 2. Square areas vs rectangle area (top face area)
        assert right_area < rect_area, \
            f"Right square area {right_area} must be < rect area {rect_area}"
        assert left_area < rect_area, \
            f"Left square area {left_area} must be < rect area {rect_area}"
    
        # 3. Left square is 75% smaller than right square (left = 25% of right)
        assert abs(left_area / right_area - 0.25) < 0.001, \
            f"Left/right area ratio: expected 0.25, got {left_area/right_area:.4f}"
    
        # 4. Right square extruded by 2× left square height
        assert abs(right_height / left_height - 2.0) < 0.001, \
            f"Right/left height ratio: expected 2.0, got {right_height/left_height:.4f}"
    
        # 5. Right square touches right edge of rectangle (xmin of right sq == xmax of rect)
        assert abs(bb2.xmin - rect_length / 2.0) < TOL, \
            f"Right sq xmin={bb2.xmin:.3f} should equal rect right edge={rect_length/2:.3f}"
    
        # 6. Left square touches left edge of rectangle (xmax of left sq == xmin of rect)
        assert abs(bb3.xmax - (-rect_length / 2.0)) < TOL, \
            f"Left sq xmax={bb3.xmax:.3f} should equal rect left edge={-rect_length/2:.3f}"
    
        # 7. Overall bounding box of compound
        assert abs(bb_all.xlen - expected_xlen) < TOL, \
            f"Overall xlen: expected {expected_xlen}, got {bb_all.xlen:.3f}"
        assert abs(bb_all.ylen - expected_ylen) < TOL, \
            f"Overall ylen: expected {expected_ylen}, got {bb_all.ylen:.3f}"
        assert abs(bb_all.zlen - expected_zlen) < TOL, \
            f"Overall zlen: expected {expected_zlen}, got {bb_all.zlen:.3f}"
    
        # 8. Total volume
        assert abs(total_vol - expected_total_vol) < TOL, \
            f"Total volume: expected {expected_total_vol:.2f}, got {total_vol:.2f}"
    
        # 9. Three solids in the compound
        assert result.solids().size() == 3, \
            f"Expected 3 solids, got {result.solids().size()}"
    
        # 10. All shapes sit on z=0 plane
        assert abs(bb_all.zmin - 0.0) < TOL, \
            f"All shapes should start at z=0, got zmin={bb_all.zmin:.3f}"
    
        # 11. Compound spans correct x range
        assert abs(bb_all.xmin - left_cx + left_side/2) < TOL, \
            f"xmin: expected {left_cx - left_side/2:.3f}, got {bb_all.xmin:.3f}"
        assert abs(bb_all.xmax - (rect_length/2 + right_side)) < TOL, \
            f"xmax: expected {rect_length/2 + right_side:.3f}, got {bb_all.xmax:.3f}"
    
        print("\n[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009529/gpt_generated.stl')
