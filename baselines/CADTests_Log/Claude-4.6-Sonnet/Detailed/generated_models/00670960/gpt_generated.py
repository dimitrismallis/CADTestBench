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
        rect_len = 0.75          # X dimension
        rect_wid = 0.605769      # Y dimension
        extrude_h = 0.018035     # Z extrusion height
    
        trap_base = 0.375        # trapezium base length
        trap_side = 0.028846     # angular side length
        trap_angle_deg = 45.0    # base angle in degrees
        trap_angle_rad = math.radians(trap_angle_deg)
    
        # Derived trapezium dimensions
        trap_height = trap_side * math.sin(trap_angle_rad)   # height of trapezium
        trap_dx = trap_side * math.cos(trap_angle_rad)       # horizontal inset per side
        trap_top = trap_base - 2 * trap_dx                   # top width of trapezium
    
        print(f"[Params] rect: {rect_len} x {rect_wid}, extrude: {extrude_h}")
        print(f"[Params] trap_base={trap_base}, trap_side={trap_side}, trap_angle={trap_angle_deg}°")
        print(f"[Params] trap_height={trap_height:.6f}, trap_dx={trap_dx:.6f}, trap_top={trap_top:.6f}")
    
        # --- Step 1: Build the combined 2D profile ---
        # Rectangle centered at origin: X in [-0.375, 0.375], Y in [-rect_wid/2, rect_wid/2]
        # Shorter edges are at X = -0.375 and X = +0.375 (length = rect_wid = 0.605769)
        # Attach trapezium to the LEFT shorter edge (X = -0.375), extending in -X direction
        # "slightly to the right of center of the shorter edge" means slightly in +Y
    
        # Let's place trapezium on the left edge (X = -0.375)
        # The trapezium base center is slightly to the right of the shorter edge center
        # "right" when looking at the left edge from outside = +Y direction
        # Let's use a small offset: offset_y = 0.01 (small positive Y shift)
        # Actually "slightly to the right" is ambiguous - let's use a minimal offset
        # The center of the shorter edge is at Y=0, slightly to the right = small +Y
        # We'll use offset = 0.01 as a reasonable "slight" offset
    
        trap_center_y = 0.01  # slight offset to the right
    
        # Trapezium vertices (base on X = -0.375, extending left in -X):
        # Base: from (−0.375, trap_center_y − trap_base/2) to (−0.375, trap_center_y + trap_base/2)
        # Top: from (−0.375 − trap_height, trap_center_y − trap_top/2) to (−0.375 − trap_height, trap_center_y + trap_top/2)
    
        # Rectangle corners (centered):
        rx_min = -rect_len / 2   # -0.375
        rx_max =  rect_len / 2   #  0.375
        ry_min = -rect_wid / 2   # -0.302885
        ry_max =  rect_wid / 2   #  0.302885
    
        # Trapezium base on left edge (X = rx_min = -0.375)
        tb_y1 = trap_center_y - trap_base / 2   # bottom of base
        tb_y2 = trap_center_y + trap_base / 2   # top of base
        tt_y1 = trap_center_y - trap_top / 2    # bottom of top
        tt_y2 = trap_center_y + trap_top / 2    # top of top
        trap_x_top = rx_min - trap_height       # X of trapezium top edge
    
        print(f"[Step 1] Rectangle: X=[{rx_min}, {rx_max}], Y=[{ry_min:.6f}, {ry_max:.6f}]")
        print(f"[Step 1] Trapezium base Y: [{tb_y1:.6f}, {tb_y2:.6f}]")
        print(f"[Step 1] Trapezium top Y: [{tt_y1:.6f}, {tt_y2:.6f}]")
        print(f"[Step 1] Trapezium top X: {trap_x_top:.6f}")
    
        # Build combined profile as a closed wire using lineTo
        # Start at bottom-left of rectangle (going clockwise when viewed from +Z)
        # We'll trace the outer boundary of the combined shape:
        # The combined shape: rectangle + trapezium on left side
        # Going counter-clockwise (standard for CadQuery face):
        # Start at (rx_min, ry_min) → bottom-left of rect
        # → (rx_max, ry_min) → bottom-right
        # → (rx_max, ry_max) → top-right
        # → (rx_min, ry_max) → top-left
        # Then along left edge down to trapezium top-left junction
        # → (rx_min, tb_y2) → top of trapezium base
        # → (trap_x_top, tt_y2) → top of trapezium
        # → (trap_x_top, tt_y1) → bottom of trapezium
        # → (rx_min, tb_y1) → bottom of trapezium base
        # → (rx_min, ry_min) → back to start
    
        # But we need to handle the case where tb_y2 < ry_max and tb_y1 > ry_min
        # (trapezium base is within the left edge span)
        print(f"[Step 1] ry_min={ry_min:.6f}, tb_y1={tb_y1:.6f}, tb_y2={tb_y2:.6f}, ry_max={ry_max:.6f}")
        print(f"[Step 1] Trapezium fits within left edge: {ry_min < tb_y1 and tb_y2 < ry_max}")
    
        # Build the profile
        profile = (
            cq.Workplane("XY")
            .moveTo(rx_min, ry_min)
            .lineTo(rx_max, ry_min)
            .lineTo(rx_max, ry_max)
            .lineTo(rx_min, ry_max)
            .lineTo(rx_min, tb_y2)
            .lineTo(trap_x_top, tt_y2)
            .lineTo(trap_x_top, tt_y1)
            .lineTo(rx_min, tb_y1)
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire_count = profile.wires().size()
        print(f"[Step 1 - Profile] Wire count: {wire_count} (expected: 1)")
        print(f"[Step 1 - Profile] {'PASS' if wire_count == 1 else 'MISMATCH: wire count wrong'}")
    
        # --- Step 2: Extrude the profile ---
        result = profile.extrude(extrude_h)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x=[{bb.xmin:.6f}, {bb.xmax:.6f}] len={bb.xlen:.6f}")
        print(f"[Step 2 - Extrude] BoundingBox: y=[{bb.ymin:.6f}, {bb.ymax:.6f}] len={bb.ylen:.6f}")
        print(f"[Step 2 - Extrude] BoundingBox: z=[{bb.zmin:.6f}, {bb.zmax:.6f}] len={bb.zlen:.6f}")
    
        expected_xlen = rect_len + trap_height
        expected_ylen = rect_wid
        expected_zlen = extrude_h
        print(f"[Step 2 - Extrude] Expected xlen~{expected_xlen:.6f}, ylen~{expected_ylen:.6f}, zlen~{expected_zlen:.6f}")
        print(f"[Step 2 - Extrude] xlen {'PASS' if abs(bb.xlen - expected_xlen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] ylen {'PASS' if abs(bb.ylen - expected_ylen) < 0.001 else 'MISMATCH'}")
        print(f"[Step 2 - Extrude] zlen {'PASS' if abs(bb.zlen - expected_zlen) < 0.001 else 'MISMATCH'}")
    
        vol = result.val().Volume()
        # Volume = (rect area + trap area) * height
        rect_area = rect_len * rect_wid
        trap_area = 0.5 * (trap_base + trap_top) * trap_height
        expected_vol = (rect_area + trap_area) * extrude_h
        print(f"[Step 2 - Extrude] Volume: {vol:.8f}, expected: {expected_vol:.8f}")
        print(f"[Step 2 - Extrude] Volume {'PASS' if abs(vol - expected_vol) / expected_vol < 0.01 else 'MISMATCH'}")
    
        face_count = result.faces().size()
        print(f"[Step 2 - Extrude] Face count: {face_count}")
        # The profile has 8 edges → 8 side faces + 2 top/bottom = 10 faces
        print(f"[Step 2 - Extrude] Face count {'PASS' if face_count == 10 else 'MISMATCH (expected 10)'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
    
        # X extent: rectangle (0.75) + trapezium height (~0.020408)
        assert abs(bb.xlen - (rect_len + trap_height)) < TOL, \
            f"X extent: expected {rect_len + trap_height:.6f}, got {bb.xlen:.6f}"
    
        # Y extent: should be rect_wid (trapezium base 0.375 < rect_wid 0.605769)
        assert abs(bb.ylen - rect_wid) < TOL, \
            f"Y extent: expected {rect_wid:.6f}, got {bb.ylen:.6f}"
    
        # Z extent: extrusion height
        assert abs(bb.zlen - extrude_h) < TOL, \
            f"Z extent: expected {extrude_h:.6f}, got {bb.zlen:.6f}"
    
        # Volume check
        rect_area = rect_len * rect_wid
        trap_area = 0.5 * (trap_base + trap_top) * trap_height
        expected_vol = (rect_area + trap_area) * extrude_h
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: 8-sided profile → 8 lateral faces + 2 caps = 10
        assert result.faces().size() == 10, \
            f"Face count: expected 10, got {result.faces().size()}"
    
        # Top and bottom faces exist
        assert result.faces(">Z").size() >= 1, "No top face found"
        assert result.faces("<Z").size() >= 1, "No bottom face found"
    
        # The solid contains the rectangle center point
        center_pt = cq.Vector(0, 0, extrude_h / 2)
        assert result.val().isInside(center_pt), \
            f"Center point {center_pt} should be inside the solid"
    
        # The trapezium region is present (point inside trapezium area)
        trap_mid_x = rx_min - trap_height / 2
        trap_mid_y = trap_center_y
        trap_pt = cq.Vector(trap_mid_x, trap_mid_y, extrude_h / 2)
        assert result.val().isInside(trap_pt), \
            f"Trapezium midpoint {trap_pt} should be inside the solid"
    
        # Trapezium is NOT as wide as the rectangle (base 0.375 < rect_wid 0.605769)
        assert trap_base < rect_wid, \
            f"Trapezium base ({trap_base}) should be less than rect width ({rect_wid})"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00670960/gpt_generated.stl')
