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
        bottom_len = 0.628103
        top_len    = 0.240157
        height     = 0.722001
        top_shift  = 0.009237   # top edge center shifted right from bottom center
        extrude_h  = 0.011084
        translate_x = -0.018474  # final translation left
    
        # --- Step 1: Compute trapezoid vertices ---
        # Bottom edge centered at x=0
        bx_left  = -bottom_len / 2.0
        bx_right =  bottom_len / 2.0
        by = 0.0
    
        # Top edge centered at x = top_shift
        tx_left  = top_shift - top_len / 2.0
        tx_right = top_shift + top_len / 2.0
        ty = height
    
        print(f"[Step 1 - Vertices]")
        print(f"  Bottom left:  ({bx_left:.6f}, {by})")
        print(f"  Bottom right: ({bx_right:.6f}, {by})")
        print(f"  Top left:     ({tx_left:.6f}, {ty})")
        print(f"  Top right:    ({tx_right:.6f}, {ty})")
    
        # Verify base angle (left side)
        dx_left = tx_left - bx_left
        base_angle_left = math.degrees(math.atan2(height, abs(dx_left)))
        print(f"  Left base angle: {base_angle_left:.2f}° (expected ~70°)")
    
        # Verify base angle (right side)
        dx_right = bx_right - tx_right
        base_angle_right = math.degrees(math.atan2(height, abs(dx_right)))
        print(f"  Right base angle: {base_angle_right:.2f}° (expected ~70°)")
    
        # --- Step 2: Create the trapezoid sketch and extrude ---
        # Use Workplane XY, draw the trapezoid as a closed wire, then extrude
        result = (
            cq.Workplane("XY")
            .moveTo(bx_left, by)
            .lineTo(bx_right, by)
            .lineTo(tx_right, ty)
            .lineTo(tx_left, ty)
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        face_count = result.faces().size()
        print(f"\n[Step 2 - Extrude]")
        print(f"  BoundingBox: x=[{bb.xmin:.6f}, {bb.xmax:.6f}] xlen={bb.xlen:.6f}")
        print(f"               y=[{bb.ymin:.6f}, {bb.ymax:.6f}] ylen={bb.ylen:.6f}")
        print(f"               z=[{bb.zmin:.6f}, {bb.zmax:.6f}] zlen={bb.zlen:.6f}")
        print(f"  Volume: {vol:.8f}")
        # Expected volume ≈ trapezoid area * extrude_h
        trap_area = 0.5 * (bottom_len + top_len) * height
        expected_vol = trap_area * extrude_h
        print(f"  Expected volume: {expected_vol:.8f}")
        print(f"  Face count: {face_count} (expected 6 for a prism)")
        print(f"  Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        print(f"  xlen {'PASS' if abs(bb.xlen - bottom_len) < 0.01 else 'MISMATCH: expected ~' + str(bottom_len)}")
        print(f"  ylen {'PASS' if abs(bb.ylen - height) < 0.01 else 'MISMATCH: expected ~' + str(height)}")
        print(f"  zlen {'PASS' if abs(bb.zlen - extrude_h) < 0.01 else 'MISMATCH: expected ~' + str(extrude_h)}")
    
        # --- Step 3: Translate left by 0.018474 ---
        result = result.translate((translate_x, 0, 0))
    
        # --- Debug: Step 3 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        print(f"\n[Step 3 - Translate]")
        print(f"  BoundingBox: x=[{bb2.xmin:.6f}, {bb2.xmax:.6f}] xlen={bb2.xlen:.6f}")
        print(f"               y=[{bb2.ymin:.6f}, {bb2.ymax:.6f}] ylen={bb2.ylen:.6f}")
        print(f"               z=[{bb2.zmin:.6f}, {bb2.zmax:.6f}] zlen={bb2.zlen:.6f}")
        print(f"  Volume after translate: {vol2:.8f}")
        # After translation, xmin should be bx_left + translate_x
        expected_xmin = bx_left + translate_x
        expected_xmax = bx_right + translate_x
        print(f"  Expected xmin: {expected_xmin:.6f}, got: {bb2.xmin:.6f} {'PASS' if abs(bb2.xmin - expected_xmin) < 0.001 else 'MISMATCH'}")
        print(f"  Expected xmax: {expected_xmax:.6f}, got: {bb2.xmax:.6f} {'PASS' if abs(bb2.xmax - expected_xmax) < 0.001 else 'MISMATCH'}")
        print(f"  Volume preserved {'PASS' if abs(vol2 - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box checks
        assert abs(bb_f.xlen - bottom_len) < TOL, \
            f"xlen: expected {bottom_len}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - height) < TOL, \
            f"ylen: expected {height}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - extrude_h) < TOL, \
            f"zlen: expected {extrude_h}, got {bb_f.zlen}"
    
        # X position after translation
        assert abs(bb_f.xmin - (bx_left + translate_x)) < TOL, \
            f"xmin: expected {bx_left + translate_x:.6f}, got {bb_f.xmin:.6f}"
        assert abs(bb_f.xmax - (bx_right + translate_x)) < TOL, \
            f"xmax: expected {bx_right + translate_x:.6f}, got {bb_f.xmax:.6f}"
    
        # Y position unchanged
        assert abs(bb_f.ymin - 0.0) < TOL, \
            f"ymin: expected 0.0, got {bb_f.ymin}"
        assert abs(bb_f.ymax - height) < TOL, \
            f"ymax: expected {height}, got {bb_f.ymax}"
    
        # Z position: extrude from 0 to extrude_h
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - extrude_h) < TOL, \
            f"zmax: expected {extrude_h}, got {bb_f.zmax}"
    
        # Volume check
        trap_area = 0.5 * (bottom_len + top_len) * height
        expected_vol = trap_area * extrude_h
        assert abs(vol_f - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.8f}, got {vol_f:.8f}"
    
        # Face count: trapezoid prism has 6 faces (2 trapezoid + 4 sides)
        fc = result.faces().size()
        assert fc == 6, f"Face count: expected 6, got {fc}"
    
        # Base angle check (left side): should be ~70°
        assert abs(base_angle_left - 70) < 10, \
            f"Left base angle: expected ~70°, got {base_angle_left:.2f}°"
        assert abs(base_angle_right - 70) < 10, \
            f"Right base angle: expected ~70°, got {base_angle_right:.2f}°"
    
        # Isosceles check: both base angles should be close to each other
        assert abs(base_angle_left - base_angle_right) < 5, \
            f"Not isosceles: left={base_angle_left:.2f}°, right={base_angle_right:.2f}°"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"  Trapezoid plate: bottom={bottom_len}, top={top_len}, height={height}")
        print(f"  Extruded by {extrude_h}, translated by {translate_x}")
        print(f"  Final volume: {vol_f:.8f}")
        print(f"  Final bbox: x=[{bb_f.xmin:.6f}, {bb_f.xmax:.6f}], y=[{bb_f.ymin:.6f}, {bb_f.ymax:.6f}], z=[{bb_f.zmin:.6f}, {bb_f.zmax:.6f}]")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00999141/gpt_generated.stl')
