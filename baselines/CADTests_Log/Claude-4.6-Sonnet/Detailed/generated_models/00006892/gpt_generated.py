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
        length = 1.5
        width  = 0.52105
        height = 0.15789
        semi_diameter = 1.701232
        semi_radius   = semi_diameter / 2.0  # ~0.850616
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = length * width * height
        print(f"[Step 1 - Base prism] BoundingBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 1 - Base prism] Expected:    x={length:.5f}, y={width:.5f}, z={height:.5f}")
        print(f"[Step 1 - Base prism] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base prism] Faces: {result.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base prism] {'PASS' if abs(bb.xlen - length) < 0.001 and abs(bb.ylen - width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create semi-circle cutter ---
        # The semi-circle cuts from the FRONT face (y = +width/2) inward (-Y direction).
        # Profile is in the XY plane, extruded through Z (height direction).
        #
        # Strategy: Build a half-disk directly using wire operations.
        # The half-disk has:
        #   - Flat edge at y = y_front, from x = -semi_radius to x = +semi_radius
        #   - Arc from (+semi_radius, y_front) curving down to (0, y_front - semi_radius)
        #     and back to (-semi_radius, y_front)
        #
        # We use moveTo + lineTo + threePointArc + close on the XY plane,
        # then extrude in Z (centered on z=0 to cover the full prism height).
    
        y_front = width / 2.0  # +0.26053
    
        # Extrude height: make it larger than prism height to ensure full cut
        extrude_h = height * 2.0
    
        # Build the half-disk profile on XY plane, then extrude in +Z and -Z
        # by using a centered box approach:
        # 1. Draw profile at z=0 on XY plane
        # 2. Extrude upward by extrude_h
        # 3. Mirror downward (or use both=True carefully)
        #
        # Actually, let's use a clean approach:
        # Build the profile wire, extrude with centered=True equivalent by
        # placing the workplane at z=-extrude_h/2 and extruding upward by extrude_h.
    
        semi_cutter = (
            cq.Workplane(cq.Plane(origin=(0, 0, -extrude_h/2),
                                  xDir=(1, 0, 0),
                                  normal=(0, 0, 1)))
            .moveTo(-semi_radius, y_front)
            .lineTo(semi_radius, y_front)
            .threePointArc((0.0, y_front - semi_radius), (-semi_radius, y_front))
            .close()
            .extrude(extrude_h)
        )
    
        # --- Debug: Step 2 ---
        bb2 = semi_cutter.val().BoundingBox()
        print(f"[Step 2 - Semi-circle cutter] BoundingBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Semi-circle cutter] xmin={bb2.xmin:.5f}, xmax={bb2.xmax:.5f}")
        print(f"[Step 2 - Semi-circle cutter] ymin={bb2.ymin:.5f}, ymax={bb2.ymax:.5f}")
        print(f"[Step 2 - Semi-circle cutter] zmin={bb2.zmin:.5f}, zmax={bb2.zmax:.5f}")
        print(f"[Step 2 - Semi-circle cutter] Expected: x={semi_diameter:.5f}, y={semi_radius:.5f}, z={extrude_h:.5f}")
        print(f"[Step 2 - Semi-circle cutter] Expected ymax~{y_front:.5f}, ymin~{y_front - semi_radius:.5f}")
        print(f"[Step 2 - Semi-circle cutter] Volume: {semi_cutter.val().Volume():.6f}")
        expected_cutter_vol = (math.pi * semi_radius**2 / 2.0) * extrude_h
        print(f"[Step 2 - Semi-circle cutter] Expected volume: {expected_cutter_vol:.6f}")
        print(f"[Step 2 - Semi-circle cutter] Faces: {semi_cutter.faces().size()} (expected: 3)")
        x_ok = abs(bb2.xlen - semi_diameter) < 0.01
        y_ok = abs(bb2.ymax - y_front) < 0.01
        ylen_ok = abs(bb2.ylen - semi_radius) < 0.01
        z_ok = abs(bb2.zlen - extrude_h) < 0.01
        vol_ok = abs(semi_cutter.val().Volume() - expected_cutter_vol) / expected_cutter_vol < 0.01
        print(f"[Step 2 - Semi-circle cutter] x_ok={x_ok}, y_ok={y_ok}, ylen_ok={ylen_ok}, z_ok={z_ok}, vol_ok={vol_ok}")
        print(f"[Step 2 - Semi-circle cutter] {'PASS' if x_ok and y_ok and ylen_ok and z_ok and vol_ok else 'MISMATCH: cutter geometry wrong'}")
    
        # --- Step 3: Cut the semi-circle from the prism ---
        result = result.cut(semi_cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 3 - After cut] BoundingBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - After cut] Volume: {vol3:.6f} (should be < {expected_vol:.6f} and > 0)")
        print(f"[Step 3 - After cut] Faces: {result.faces().size()}")
        print(f"[Step 3 - After cut] Cylindrical faces: {cyl_faces}")
        print(f"[Step 3 - After cut] {'PASS' if vol3 < expected_vol and vol3 > 0 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Compute expected volume analytically ---
        # The prism spans x: [-0.75, +0.75], y: [-width/2, +width/2], z: [-height/2, +height/2]
        # The cutter is a half-disk: center at (0, y_front=+width/2), radius=semi_radius,
        # covering y from (y_front - semi_radius) to y_front.
        # Since semi_radius (0.850616) > width (0.52105), the arc extends beyond the back face.
        #
        # Cut volume = integral over y from -width/2 to +width/2 of chord_width(y) * height dy
        # where chord_width(y) = 2 * min(sqrt(r^2 - (y_front - y)^2), length/2)
        n_steps = 100000
        dy = width / n_steps
        cut_area = 0.0
        for i in range(n_steps):
            y = -width/2.0 + (i + 0.5) * dy
            u = y_front - y  # distance from front face center
            if u <= semi_radius:
                chord_half = math.sqrt(max(0.0, semi_radius**2 - u**2))
                chord_half = min(chord_half, length / 2.0)
                cut_area += 2.0 * chord_half * dy
        expected_cut_vol = cut_area * height
        expected_remaining_vol = expected_vol - expected_cut_vol
        print(f"[Step 4 - Expected] Cut volume: {expected_cut_vol:.6f}")
        print(f"[Step 4 - Expected] Remaining volume: {expected_remaining_vol:.6f}")
        print(f"[Step 4 - Expected] Actual volume: {vol3:.6f}")
        print(f"[Step 4 - Expected] {'PASS' if abs(vol3 - expected_remaining_vol) / expected_vol < 0.02 else 'MISMATCH: volume differs from expected'}")
    
        # --- Analytical point classification ---
        def in_cut_region(x, y):
            """True if point (x,y) is inside the semi-circle cut region (in XY plane)."""
            dist2 = x**2 + (y_front - y)**2
            return dist2 < semi_radius**2
    
        def in_prism_xy(x, y):
            """True if point (x,y) is inside the prism footprint."""
            return abs(x) < length/2.0 and abs(y) < width/2.0
    
        # Find a solid test point: in prism but NOT in cut
        # Back corners have largest distance from cut center
        # At x=0.74, y=-width/2+epsilon: dist = sqrt(0.74^2 + (y_front+width/2)^2)
        #   = sqrt(0.5476 + width^2) = sqrt(0.5476 + 0.27149) = sqrt(0.81909) = 0.9050 > semi_radius
        solid_x = 0.74
        solid_y = -width/2.0 + 0.005
        dist_solid = math.sqrt(solid_x**2 + (y_front - solid_y)**2)
        print(f"[Step 4 - Solid point] ({solid_x}, {solid_y:.5f}): dist={dist_solid:.5f}, r={semi_radius:.5f}")
        print(f"[Step 4 - Solid point] in_cut={in_cut_region(solid_x, solid_y)}, in_prism={in_prism_xy(solid_x, solid_y)}")
    
        # Cut test point: near front face center
        cut_x, cut_y = 0.0, y_front - 0.05
        print(f"[Step 4 - Cut point] ({cut_x}, {cut_y:.5f}): dist={math.sqrt(cut_x**2 + (y_front-cut_y)**2):.5f}, r={semi_radius:.5f}")
        print(f"[Step 4 - Cut point] in_cut={in_cut_region(cut_x, cut_y)}, in_prism={in_prism_xy(cut_x, cut_y)}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box X and Z should remain the same
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - length) < TOL, \
            f"X length: expected {length}, got {bb_final.xlen}"
        assert abs(bb_final.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_final.zlen}"
    
        # Volume must be less than the full prism volume and positive
        assert result.val().Volume() < expected_vol, \
            f"Volume should be less than {expected_vol:.6f}, got {result.val().Volume():.6f}"
        assert result.val().Volume() > 0, \
            f"Volume should be positive, got {result.val().Volume():.6f}"
    
        # Volume should be close to analytically expected value (within 2%)
        assert abs(result.val().Volume() - expected_remaining_vol) / expected_vol < 0.02, \
            f"Volume: expected ~{expected_remaining_vol:.6f}, got {result.val().Volume():.6f}"
    
        # Should have at least 1 cylindrical face (the arc of the semi-circle)
        n_cyl = result.faces("%Cylinder").size()
        assert n_cyl >= 1, f"Expected at least 1 cylindrical face, got {n_cyl}"
    
        # The cut should be symmetric about x=0
        com = cq.Shape.centerOfMass(result.val())
        print(f"[Final] Center of mass: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
        assert abs(com.x) < TOL, \
            f"Center of mass X should be ~0 (symmetric), got {com.x}"
        assert abs(com.z) < TOL, \
            f"Center of mass Z should be ~0 (symmetric), got {com.z}"
    
        # Point near front face center should be outside (in cut region)
        test_point_cut = (0.0, y_front - 0.05, 0.0)
        assert not result.val().isInside(test_point_cut), \
            f"Point {test_point_cut} should be outside (in cut region)"
    
        # Back corner point should be inside (not cut)
        assert not in_cut_region(solid_x, solid_y), \
            f"Test point ({solid_x}, {solid_y}) should be analytically outside cut"
        assert in_prism_xy(solid_x, solid_y), \
            f"Test point ({solid_x}, {solid_y}) should be analytically inside prism"
        test_point_solid = (solid_x, solid_y, 0.0)
        assert result.val().isInside(test_point_solid), \
            f"Point {test_point_solid} should be inside solid (back corner not cut)"
    
        print("[Final] All assertions passed!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00006892/gpt_generated.stl')
