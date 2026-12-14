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
        scale_factor = 9.711714302145034
        extrude_height = 0.0634998086654784
    
        # Star points (closed polyline — last point repeats first)
        star_points = [
            (0,          0.07722659),
            (0.01489577, 0.03904715),
            (0.07129721, 0.03904715),
            (0.01778815, 0.01070181),
            (0.05105054, -0.0378901),
            (0,          -0.0083879),
            (-0.0539429, -0.03470857),
            (-0.02183747, 0.006074),
            (-0.07071871, 0.02429601),
            (-0.01865585, 0.036444),
            (0.0,         0.0772265),   # closing point (≈ first point)
        ]
    
        # --- Step 1: Build the star profile as a closed wire and extrude ---
        # Start at the first point, draw lines to each subsequent point, close
        wp = cq.Workplane("XY")
    
        # Move to start point
        wp = wp.moveTo(star_points[0][0], star_points[0][1])
    
        # Draw lines through all intermediate points
        for pt in star_points[1:]:
            wp = wp.lineTo(pt[0], pt[1])
    
        # Close the wire
        wp = wp.close()
    
        # --- Debug: Step 1 (wire) ---
        wire_count = wp.size()
        print(f"[Step 1 - Wire] Stack size: {wire_count}")
        print(f"[Step 1 - Wire] Expected: at least 1 pending wire")
    
        # --- Step 2: Extrude the star profile ---
        result = wp.extrude(extrude_height)
    
        # --- Debug: Step 2 (extrude) ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.5f}, {bb.xmax:.5f}] xlen={bb.xlen:.5f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.5f}, {bb.ymax:.5f}] ylen={bb.ylen:.5f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.5f}, {bb.zmax:.5f}] zlen={bb.zlen:.5f}")
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}")
        print(f"[Step 2 - Extrude] Expected zlen ≈ {extrude_height:.8f}")
        print(f"[Step 2 - Extrude] zlen PASS/MISMATCH: {'PASS' if abs(bb.zlen - extrude_height) < 1e-5 else 'MISMATCH'}")
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count} (star has 10 side faces + 2 caps = 12 expected)")
    
        # --- Step 3: Scale the model ---
        # CadQuery doesn't have a direct .scale() on Workplane, use the underlying shape
        solid = result.val()
        scaled_solid = solid.scale(scale_factor)
    
        # Wrap back into a Workplane
        result_scaled = cq.Workplane("XY").add(scaled_solid)
    
        # --- Debug: Step 3 (scale) ---
        bb_s = result_scaled.val().BoundingBox()
        vol_s = result_scaled.val().Volume()
        expected_xlen = bb.xlen * scale_factor
        expected_ylen = bb.ylen * scale_factor
        expected_zlen = bb.zlen * scale_factor
        expected_vol  = vol * (scale_factor ** 3)
        print(f"[Step 3 - Scale] BoundingBox: x=[{bb_s.xmin:.5f}, {bb_s.xmax:.5f}] xlen={bb_s.xlen:.5f}")
        print(f"[Step 3 - Scale] BoundingBox: y=[{bb_s.ymin:.5f}, {bb_s.ymax:.5f}] ylen={bb_s.ylen:.5f}")
        print(f"[Step 3 - Scale] BoundingBox: z=[{bb_s.zmin:.5f}, {bb_s.zmax:.5f}] zlen={bb_s.zlen:.5f}")
        print(f"[Step 3 - Scale] Volume: {vol_s:.5f}")
        print(f"[Step 3 - Scale] Expected xlen ≈ {expected_xlen:.5f}")
        print(f"[Step 3 - Scale] Expected ylen ≈ {expected_ylen:.5f}")
        print(f"[Step 3 - Scale] Expected zlen ≈ {expected_zlen:.5f}")
        print(f"[Step 3 - Scale] Expected volume ≈ {expected_vol:.5f}")
        print(f"[Step 3 - Scale] xlen PASS/MISMATCH: {'PASS' if abs(bb_s.xlen - expected_xlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Scale] ylen PASS/MISMATCH: {'PASS' if abs(bb_s.ylen - expected_ylen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Scale] zlen PASS/MISMATCH: {'PASS' if abs(bb_s.zlen - expected_zlen) < 0.01 else 'MISMATCH'}")
        print(f"[Step 3 - Scale] vol  PASS/MISMATCH: {'PASS' if abs(vol_s - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
        face_count_s = result_scaled.faces().size()
        print(f"[Step 3 - Scale] Face count: {face_count_s} (expected same as pre-scale: {face_count})")
    
        # --- Final object verification ---
        TOL = 0.01
        bb_f = result_scaled.val().BoundingBox()
        vol_f = result_scaled.val().Volume()
    
        # Bounding box checks (scaled from raw geometry)
        assert abs(bb_f.xlen - expected_xlen) < TOL, \
            f"X extent: expected {expected_xlen:.5f}, got {bb_f.xlen:.5f}"
        assert abs(bb_f.ylen - expected_ylen) < TOL, \
            f"Y extent: expected {expected_ylen:.5f}, got {bb_f.ylen:.5f}"
        assert abs(bb_f.zlen - expected_zlen) < TOL, \
            f"Z extent (height): expected {expected_zlen:.5f}, got {bb_f.zlen:.5f}"
    
        # Volume check (within 1%)
        assert abs(vol_f - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.4f}, got {vol_f:.4f}"
    
        # Face count: star has 10 side faces + 2 flat caps = 12
        assert face_count_s == 12, \
            f"Face count: expected 12, got {face_count_s}"
    
        # The solid should contain its own centroid
        center = result_scaled.val().Center()
        assert result_scaled.val().isInside((center.x, center.y, center.z)), \
            f"Center point {center} should be inside the solid"
    
        # Z should start at 0 (extruded upward from XY plane)
        assert abs(bb_f.zmin) < TOL, \
            f"Z min should be ~0, got {bb_f.zmin:.5f}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result_scaled
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681589/gpt_generated.stl')
