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
        base_length = 0.676776   # total X span
        extrude_depth = 0.75     # extrusion along Z (CadQuery extrudes in Z from XY plane)
        base_width = 0.20312     # noted but extrude_depth used for 3D depth
    
        # Heights (Y values in 2D profile on XY plane)
        y_base = 0.0
        y_peak1 = 0.102138       # left mountain peak
        y_trough1 = 0.059507     # trough between mountain 1 and 2
        y_peak2 = 0.135891       # center mountain peak (equilateral, tallest)
        y_trough2 = 0.05773      # trough between mountain 2 and 3
        y_peak3 = 0.089704       # right mountain peak
    
        # X translation
        x_translate = -0.349931
    
        # X positions: distribute 6 segments evenly across base_length
        # Points: x0(left base), x1(peak1), x2(trough1), x3(peak2), x4(trough2), x5(peak3), x6(right base)
        seg = base_length / 6.0
        x0 = 0.0
        x1 = seg * 1   # peak1
        x2 = seg * 2   # trough1
        x3 = seg * 3   # peak2 (center)
        x4 = seg * 4   # trough2
        x5 = seg * 5   # peak3
        x6 = base_length
    
        print(f"[Params] base_length={base_length}, seg={seg:.6f}")
        print(f"[Params] X positions: x0={x0:.6f}, x1={x1:.6f}, x2={x2:.6f}, x3={x3:.6f}, x4={x4:.6f}, x5={x5:.6f}, x6={x6:.6f}")
        print(f"[Params] Y heights: peak1={y_peak1}, trough1={y_trough1}, peak2={y_peak2}, trough2={y_trough2}, peak3={y_peak3}")
    
        # --- Step 1: Build the 2D profile polygon in XY plane ---
        # Profile vertices (X=horizontal position, Y=mountain height)
        # The profile is a closed polygon: base line at Y=0, mountain ridgeline on top
        # Going: bottom-left -> peak1 -> trough1 -> peak2 -> trough2 -> peak3 -> bottom-right -> close
    
        profile_pts = [
            (x0, y_base),       # bottom-left
            (x1, y_peak1),      # peak 1
            (x2, y_trough1),    # trough 1
            (x3, y_peak2),      # peak 2 (center, equilateral)
            (x4, y_trough2),    # trough 2
            (x5, y_peak3),      # peak 3
            (x6, y_base),       # bottom-right
        ]
    
        print(f"[Step 1] Profile points: {profile_pts}")
    
        # Build the closed polygon using lineTo on XY workplane
        result = (
            cq.Workplane("XY")
            .moveTo(profile_pts[0][0], profile_pts[0][1])
            .lineTo(profile_pts[1][0], profile_pts[1][1])
            .lineTo(profile_pts[2][0], profile_pts[2][1])
            .lineTo(profile_pts[3][0], profile_pts[3][1])
            .lineTo(profile_pts[4][0], profile_pts[4][1])
            .lineTo(profile_pts[5][0], profile_pts[5][1])
            .lineTo(profile_pts[6][0], profile_pts[6][1])
            .close()
        )
    
        # --- Debug: Step 1 ---
        wire = result.val()
        bb = wire.BoundingBox()
        print(f"[Step 1 - Profile] Wire type: {type(wire)}")
        print(f"[Step 1 - Profile] xlen={bb.xlen:.6f} (expected {base_length:.6f})")
        print(f"[Step 1 - Profile] ylen={bb.ylen:.6f} (expected {y_peak2:.6f})")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb.xlen - base_length) < 0.001 else 'MISMATCH: xlen wrong'}")
        print(f"[Step 1 - Profile] {'PASS' if abs(bb.ylen - y_peak2) < 0.001 else 'MISMATCH: ylen wrong'}")
    
        # --- Step 2: Extrude the profile along Z ---
        # On XY workplane, extrude() goes in +Z direction
        result = result.extrude(extrude_depth)
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        print(f"[Step 2 - Extrude] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Extrude] Expected: x={base_length:.6f}, y={y_peak2:.6f}, z={extrude_depth:.6f}")
        print(f"[Step 2 - Extrude] Volume: {result.val().Volume():.6f}")
        print(f"[Step 2 - Extrude] Faces: {result.faces().size()}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.xlen - base_length) < 0.001 else 'MISMATCH: xlen wrong'}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.ylen - y_peak2) < 0.001 else 'MISMATCH: ylen wrong'}")
        print(f"[Step 2 - Extrude] {'PASS' if abs(bb.zlen - extrude_depth) < 0.001 else 'MISMATCH: zlen wrong'}")
    
        # --- Step 3: Translate along X by x_translate ---
        result = result.translate((x_translate, 0, 0))
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        expected_xmin = x_translate
        expected_xmax = x_translate + base_length
        print(f"[Step 3 - Translate] BoundingBox: xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}")
        print(f"[Step 3 - Translate] Expected xmin={expected_xmin:.6f}, xmax={expected_xmax:.6f}")
        print(f"[Step 3 - Translate] xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb.xmin - expected_xmin) < 0.001 else 'MISMATCH: xmin wrong'}")
        print(f"[Step 3 - Translate] {'PASS' if abs(bb.xmax - expected_xmax) < 0.001 else 'MISMATCH: xmax wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb = result.val().BoundingBox()
    
        # Bounding box dimension checks
        # X: base_length (horizontal span of mountain profile)
        assert abs(bb.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb.xlen}"
    
        # Y: y_peak2 (tallest peak height — profile drawn in XY plane, Y is height)
        assert abs(bb.ylen - y_peak2) < TOL, \
            f"Y length (profile height): expected {y_peak2}, got {bb.ylen}"
    
        # Z: extrude_depth (extrusion goes in Z from XY plane)
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z length (extrusion depth): expected {extrude_depth}, got {bb.zlen}"
    
        # Position checks after X translation
        assert abs(bb.xmin - x_translate) < TOL, \
            f"xmin: expected {x_translate}, got {bb.xmin}"
        assert abs(bb.xmax - (x_translate + base_length)) < TOL, \
            f"xmax: expected {x_translate + base_length}, got {bb.xmax}"
    
        # Y base should be at 0 (profile starts at y=0)
        assert abs(bb.ymin - 0.0) < TOL, \
            f"ymin: expected 0.0, got {bb.ymin}"
        assert abs(bb.ymax - y_peak2) < TOL, \
            f"ymax (tallest peak): expected {y_peak2}, got {bb.ymax}"
    
        # Z should go from 0 to extrude_depth
        assert abs(bb.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - extrude_depth) < TOL, \
            f"zmax: expected {extrude_depth}, got {bb.zmax}"
    
        # Volume check using shoelace formula for polygon area × extrude_depth
        pts = profile_pts
        n = len(pts)
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += pts[i][0] * pts[j][1]
            area -= pts[j][0] * pts[i][1]
        area = abs(area) / 2.0
        expected_vol = area * extrude_depth
        actual_vol = result.val().Volume()
        print(f"[Final] Polygon area (shoelace): {area:.6f}")
        print(f"[Final] Expected volume: {expected_vol:.6f}, Actual volume: {actual_vol:.6f}")
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.6f}, got {actual_vol:.6f}"
    
        # Face count: extruded polygon with 7-segment profile
        # 7 side faces (one per profile edge) + 2 end faces (front/back) = 9 faces
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count} (expected 9)")
        assert face_count == 9, f"Face count: expected 9, got {face_count}"
    
        # Interior point check: center of the solid should be inside
        # Center peak is at x3 (after translation), y = y_peak2/2, z = extrude_depth/2
        center_x = x_translate + x3
        center_y = y_peak2 * 0.5
        center_z = extrude_depth / 2.0
        solid = result.val()
        inside = solid.isInside((center_x, center_y, center_z))
        print(f"[Final] Point ({center_x:.4f}, {center_y:.4f}, {center_z:.4f}) inside solid: {inside}")
        assert inside, f"Center point should be inside the solid"
    
        # Point above max height should be outside
        above_pt = (center_x, y_peak2 + 0.01, center_z)
        outside = not solid.isInside(above_pt)
        print(f"[Final] Point above max height outside solid: {outside}")
        assert outside, f"Point above max height should be outside the solid"
    
        # Point at trough1 height but at peak1 X should be inside (peak1 is higher than trough1)
        peak1_x = x_translate + x1
        peak1_check_y = y_peak1 * 0.5  # halfway up peak1
        peak1_inside = solid.isInside((peak1_x, peak1_check_y, center_z))
        print(f"[Final] Point at peak1 midheight inside solid: {peak1_inside}")
        assert peak1_inside, f"Point at peak1 mid-height should be inside the solid"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00671898/gpt_generated.stl')
