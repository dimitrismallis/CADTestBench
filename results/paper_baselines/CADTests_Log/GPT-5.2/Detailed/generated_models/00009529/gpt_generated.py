import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        TOL = 1e-6
    
        # --- Given base parameters (must match prompt) ---
        base_L = 1.5
        base_W = 0.55102
        base_H = 0.08347
    
        # --- Given right square (must match prompt) ---
        right_sq = 0.438776
        right_H = 0.280162
    
        # --- Enforced proportional constraints from prompt ---
        # "left surface area is 75% smaller than right" => A_left = 0.25 * A_right
        # For squares: side_left^2 = 0.25 * side_right^2 => side_left = 0.5 * side_right
        left_sq = 0.5 * right_sq
    
        # "right is extruded by twice the amount of left" => H_right = 2 * H_left
        left_H = right_H / 2.0
    
        # Derived placements (flush to base rectangle left/right edges in X)
        cx_right = base_L / 2 + right_sq / 2
        cx_left = -base_L / 2 - left_sq / 2
    
        # --- Step 1: Base extruded rectangle ---
        result = cq.Workplane("XY").rect(base_L, base_W).extrude(base_H)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = base_L * base_W * base_H
        print("[Step 1 - Base] BB (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | expected {base_L:.6f}, {base_W:.6f}, {base_H:.6f}")
        print(f"[Step 1 - Base] Volume: {vol1:.9f} | expected {expected_vol1:.9f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base] " +
              ("PASS" if (abs(bb1.xlen-base_L) < 1e-4 and abs(bb1.ylen-base_W) < 1e-4 and abs(bb1.zlen-base_H) < 1e-4)
               else "MISMATCH: base dimensions"))
    
        # --- Step 2: Add right square tower (on top of base, flush to right edge) ---
        right_tower = (
            cq.Workplane("XY")
            .center(cx_right, 0)
            .rect(right_sq, right_sq)
            .extrude(right_H)
            .translate((0, 0, base_H))
        )
        result = result.union(right_tower)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_vol2 = expected_vol1 + (right_sq * right_sq * right_H)
        rtbb = right_tower.val().BoundingBox()
        print("[Step 2 - Right tower] BB (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}")
        print(f"[Step 2 - Right tower] Volume: {vol2:.9f} | expected ~{expected_vol2:.9f}")
        print(f"[Step 2 - Right tower] Right tower xmin: {rtbb.xmin:.6f} | expected {base_L/2:.6f}")
        print("[Step 2 - Right tower] " +
              ("PASS" if abs(rtbb.xmin - (base_L/2)) < 1e-6 else "MISMATCH: not flush to base right edge"))
    
        # --- Step 3: Add left square tower (on top of base, flush to left edge) ---
        left_tower = (
            cq.Workplane("XY")
            .center(cx_left, 0)
            .rect(left_sq, left_sq)
            .extrude(left_H)
            .translate((0, 0, base_H))
        )
        result = result.union(left_tower)
    
        # --- Debug: Step 3 ---
        solid3 = result.val()
        bb3 = solid3.BoundingBox()
        vol3 = solid3.Volume()
        expected_vol3 = expected_vol1 + (right_sq * right_sq * right_H) + (left_sq * left_sq * left_H)
        ltbb = left_tower.val().BoundingBox()
        print("[Step 3 - Left tower] BB (x,y,z): "
              f"{bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}")
        print(f"[Step 3 - Left tower] Volume: {vol3:.9f} | expected ~{expected_vol3:.9f}")
        print(f"[Step 3 - Left tower] Left tower xmax: {ltbb.xmax:.6f} | expected {-base_L/2:.6f}")
        print("[Step 3 - Left tower] " +
              ("PASS" if abs(ltbb.xmax - (-base_L/2)) < 1e-6 else "MISMATCH: not flush to base left edge"))
    
        # --- Step 4: Proportion checks (debug) ---
        left_area = left_sq * left_sq
        right_area = right_sq * right_sq
        area_ratio = left_area / right_area
        height_ratio = right_H / left_H
        print(f"[Step 4 - Proportions] left_sq={left_sq:.6f}, right_sq={right_sq:.6f}")
        print(f"[Step 4 - Proportions] Area ratio L/R: {area_ratio:.6f} | expected 0.25")
        print(f"[Step 4 - Proportions] Height ratio R/L: {height_ratio:.6f} | expected 2.0")
        print("[Step 4 - Proportions] " +
              ("PASS" if (abs(area_ratio - 0.25) < 1e-6 and abs(height_ratio - 2.0) < 1e-6)
               else "MISMATCH: proportions"))
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Expected overall extents
        expected_z = base_H + max(left_H, right_H)
        expected_y = max(base_W, left_sq, right_sq)
        expected_x = base_L + left_sq + right_sq  # base plus left overhang plus right overhang
    
        assert abs(bb.zlen - expected_z) < 1e-4, f"Overall Z: expected {expected_z}, got {bb.zlen}"
        assert abs(bb.ylen - expected_y) < 1e-4, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.xlen - expected_x) < 1e-4, f"Overall X: expected {expected_x}, got {bb.xlen}"
    
        # Volume check (additive, towers sit on top of base with no overlap)
        expected_vol = expected_vol3
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.005, f"Volume: expected ~{expected_vol}, got {actual_vol}"
    
        # Flush/contact placement checks
        assert abs((cx_right - right_sq / 2) - (base_L / 2)) < TOL, "Right tower not flush to base right edge"
        assert abs((cx_left + left_sq / 2) - (-base_L / 2)) < TOL, "Left tower not flush to base left edge"
    
        # Proportional constraints (must be exact given we derived left values)
        assert abs((left_sq * left_sq) / (right_sq * right_sq) - 0.25) < 1e-9, (
            f"Area ratio L/R: expected 0.25, got {(left_sq*left_sq)/(right_sq*right_sq)}"
        )
        assert abs(right_H / left_H - 2.0) < 1e-9, f"Height ratio R/L: expected 2.0, got {right_H/left_H}"
    
        # No cylindrical faces expected
        assert final.faces("%Cylinder").size() == 0, f"Unexpected cylindrical faces: {final.faces('%Cylinder').size()}"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009529/gpt_generated.stl')
