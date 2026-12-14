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
        base_len = 1.49593
        top_len  = 0.910569
        trap_h   = 0.382114
        x_shift  = 0.026423
        width    = 0.589754  # extrusion width along Y
    
        # --- Step 1: Define the trapezoidal profile vertices ---
        x_bot_left  = x_shift - base_len / 2
        x_bot_right = x_shift + base_len / 2
        x_top_left  = x_shift - top_len / 2
        x_top_right = x_shift + top_len / 2
    
        print(f"[Step 1 - Trapezoid vertices]")
        print(f"  Bottom-left:  ({x_bot_left:.6f}, 0)")
        print(f"  Bottom-right: ({x_bot_right:.6f}, 0)")
        print(f"  Top-right:    ({x_top_right:.6f}, {trap_h:.6f})")
        print(f"  Top-left:     ({x_top_left:.6f}, {trap_h:.6f})")
        print(f"  Base length:  {x_bot_right - x_bot_left:.6f} (expected {base_len})")
        print(f"  Top length:   {x_top_right - x_top_left:.6f} (expected {top_len})")
        print(f"  Height:       {trap_h:.6f}")
        print(f"  X-shift:      {x_shift:.6f}")
    
        # --- Step 2: Build the trapezoidal wire on the XZ plane and extrude along Y ---
        # Draw trapezoid as a closed wire in the XZ plane
        # Points in (X, Z): bottom-left → bottom-right → top-right → top-left → close
        # Use both=True to extrude symmetrically in +Y and -Y directions
        result = (
            cq.Workplane("XZ")
            .moveTo(x_bot_left, 0)
            .lineTo(x_bot_right, 0)
            .lineTo(x_top_right, trap_h)
            .lineTo(x_top_left, trap_h)
            .close()
            .extrude(width / 2, both=True)  # symmetric extrusion: -width/2 to +width/2
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"\n[Step 2 - After extrude] BoundingBox:")
        print(f"  X: [{bb.xmin:.6f}, {bb.xmax:.6f}] len={bb.xlen:.6f}")
        print(f"  Y: [{bb.ymin:.6f}, {bb.ymax:.6f}] len={bb.ylen:.6f}")
        print(f"  Z: [{bb.zmin:.6f}, {bb.zmax:.6f}] len={bb.zlen:.6f}")
    
        print(f"  Expected X~{base_len:.6f}, Y~{width:.6f}, Z~{trap_h:.6f}")
    
        vol = result.val().Volume()
        trap_area = 0.5 * (base_len + top_len) * trap_h
        expected_vol = trap_area * width
        print(f"  Volume: {vol:.6f} (expected {expected_vol:.6f})")
        print(f"  Faces: {result.faces().size()}")
    
        x_pass = abs(bb.xlen - base_len) < 0.001
        y_pass = abs(bb.ylen - width) < 0.001
        z_pass = abs(bb.zlen - trap_h) < 0.001
        v_pass = abs(vol - expected_vol) / expected_vol < 0.01
        print(f"  X PASS: {x_pass}, Y PASS: {y_pass}, Z PASS: {z_pass}, Vol PASS: {v_pass}")
    
        x_center = (bb.xmin + bb.xmax) / 2
        y_center = (bb.ymin + bb.ymax) / 2
        print(f"  X center: {x_center:.6f} (expected {x_shift:.6f})")
        print(f"  Y center: {y_center:.6f} (expected 0.0)")
        print(f"  X-shift PASS: {abs(x_center - x_shift) < 0.001}")
        print(f"  Y-center PASS: {abs(y_center) < 0.001}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box X: should span base_len (bottom base dominates X extent)
        assert abs(bb.xlen - base_len) < TOL, \
            f"X length: expected {base_len}, got {bb.xlen}"
    
        # Bounding box Y: should equal width (extrusion)
        assert abs(bb.ylen - width) < TOL, \
            f"Y length (width): expected {width}, got {bb.ylen}"
    
        # Bounding box Z: should equal trap_h
        assert abs(bb.zlen - trap_h) < TOL, \
            f"Z length (height): expected {trap_h}, got {bb.zlen}"
    
        # X center should be at x_shift
        x_center = (bb.xmin + bb.xmax) / 2
        assert abs(x_center - x_shift) < TOL, \
            f"X center: expected {x_shift}, got {x_center}"
    
        # Y should be centered at 0 (symmetric extrusion)
        y_center = (bb.ymin + bb.ymax) / 2
        assert abs(y_center) < TOL, \
            f"Y center: expected 0.0, got {y_center}"
    
        # Z should start at 0 (base of trapezoid)
        assert abs(bb.zmin) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin}"
    
        # Volume check: trapezoid area × width
        trap_area = 0.5 * (base_len + top_len) * trap_h
        expected_vol = trap_area * width
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: trapezoidal prism has 6 faces
        # (2 trapezoidal end faces + 4 rectangular side faces)
        face_count = result.faces().size()
        assert face_count == 6, \
            f"Face count: expected 6, got {face_count}"
    
        # All faces should be planar
        planar_count = result.faces("%Plane").size()
        assert planar_count == 6, \
            f"Planar face count: expected 6, got {planar_count}"
    
        # No cylindrical faces
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 0, \
            f"Cylindrical face count: expected 0, got {cyl_count}"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00675952/gpt_generated.stl')
