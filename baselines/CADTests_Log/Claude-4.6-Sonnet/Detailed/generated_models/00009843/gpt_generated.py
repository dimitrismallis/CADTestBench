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
        TOL = 0.001
    
        # --- Parameters ---
        # Part 1: Base rectangle
        p1_len = 1.40217    # X
        p1_wid = 0.062517   # Y
        p1_hgt = 0.75       # Z
    
        # Part 2: Middle rectangle
        p2_len = 1.27174    # X
        p2_wid = 0.103421   # Y
        p2_hgt = 0.75       # Z
    
        # Part 3: Trapezoid prism
        # Cross-section in X-Z plane, extruded in Y
        # Base (bottom) X-width = 1.33696
        # Angle at base corners = 72 degrees
        # Height = 0.75
        p3_base = 1.33696   # bottom X-width
        p3_hgt  = 0.75      # Z height
        p3_angle = 72.0     # degrees (interior angle at base)
        # offset per side = height / tan(angle)
        p3_offset = p3_hgt / math.tan(math.radians(p3_angle))
        p3_top = p3_base - 2 * p3_offset  # top X-width
        # Y-width of trapezoid: slightly longer than p2_wid
        p3_wid = p2_wid + 0.02  # slightly longer in Y
    
        print(f"[Params] Part1: {p1_len} x {p1_wid} x {p1_hgt}")
        print(f"[Params] Part2: {p2_len} x {p2_wid} x {p2_hgt}")
        print(f"[Params] Part3 base: {p3_base}, top: {p3_top:.5f}, wid: {p3_wid:.5f}, hgt: {p3_hgt}")
        print(f"[Params] Part3 offset per side: {p3_offset:.5f}")
    
        # --- Step 1: Create Part 1 (base box) ---
        # Centered at origin in X and Y, starts at z=0
        part1 = cq.Workplane("XY").box(p1_len, p1_wid, p1_hgt, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = part1.val().BoundingBox()
        vol1 = part1.val().Volume()
        expected_vol1 = p1_len * p1_wid * p1_hgt
        print(f"\n[Step 1 - Part1 Box] BBox: x={bb1.xlen:.5f}, y={bb1.ylen:.5f}, z={bb1.zlen:.5f}")
        print(f"[Step 1 - Part1 Box] Y range: {bb1.ymin:.5f} to {bb1.ymax:.5f}")
        print(f"[Step 1 - Part1 Box] Expected: {p1_len} x {p1_wid} x {p1_hgt}")
        print(f"[Step 1 - Part1 Box] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Part1 Box] Faces: {part1.faces().size()} (expected 6)")
        print(f"[Step 1 - Part1 Box] {'PASS' if abs(bb1.xlen - p1_len) < TOL and abs(bb1.ylen - p1_wid) < TOL and abs(bb1.zlen - p1_hgt) < TOL else 'MISMATCH'}")
    
        # --- Step 2: Create Part 2 (middle box) on top of Part 1 ---
        # Part 2 sits on top of Part 1, centered in X and Y
        part2 = cq.Workplane("XY", origin=(0, 0, p1_hgt)).box(p2_len, p2_wid, p2_hgt, centered=(True, True, False))
    
        # --- Debug: Step 2 ---
        bb2 = part2.val().BoundingBox()
        vol2 = part2.val().Volume()
        expected_vol2 = p2_len * p2_wid * p2_hgt
        print(f"\n[Step 2 - Part2 Box] BBox: x={bb2.xlen:.5f}, y={bb2.ylen:.5f}, z={bb2.zlen:.5f}")
        print(f"[Step 2 - Part2 Box] Y range: {bb2.ymin:.5f} to {bb2.ymax:.5f}")
        print(f"[Step 2 - Part2 Box] Z range: {bb2.zmin:.5f} to {bb2.zmax:.5f}")
        print(f"[Step 2 - Part2 Box] Expected: {p2_len} x {p2_wid} x {p2_hgt}, z: {p1_hgt} to {p1_hgt+p2_hgt}")
        print(f"[Step 2 - Part2 Box] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Part2 Box] {'PASS' if abs(bb2.xlen - p2_len) < TOL and abs(bb2.ylen - p2_wid) < TOL and abs(bb2.zlen - p2_hgt) < TOL else 'MISMATCH'}")
    
        # --- Step 3: Create Part 3 (trapezoid prism) on top of Part 2 ---
        # The trapezoid cross-section is in the X-Z plane
        # Bottom (at z=z_start_p3): X-width = p3_base, centered at x=0
        # Top (at z=z_start_p3+p3_hgt): X-width = p3_top, centered at x=0
        # Extruded in Y by p3_wid, centered at y=0
        z_start_p3 = p1_hgt + p2_hgt  # = 1.5
    
        half_base = p3_base / 2
        half_top = p3_top / 2
        half_wid = p3_wid / 2
    
        # Build the trapezoid using vertices directly
        # We create a solid by defining 8 vertices of the trapezoidal prism
        # Bottom face (z = z_start_p3): rectangle-like but trapezoid in X
        # Actually it's a prism: uniform Y cross-section, trapezoidal X-Z profile
    
        # Use CadQuery's Workplane to draw the trapezoidal profile on XZ plane
        # then extrude symmetrically in Y direction
        # 
        # Strategy: draw profile on XZ plane at y=0, extrude both directions by half_wid
        # CadQuery extrude goes in the workplane normal direction (+Y for XZ plane)
        # To get symmetric extrusion, we use both=True parameter
    
        part3 = (
            cq.Workplane("XZ", origin=(0, 0, z_start_p3))
            .moveTo(-half_base, 0)
            .lineTo(half_base, 0)
            .lineTo(half_top, p3_hgt)
            .lineTo(-half_top, p3_hgt)
            .close()
            .extrude(half_wid, both=True)
        )
    
        # --- Debug: Step 3 ---
        bb3 = part3.val().BoundingBox()
        vol3 = part3.val().Volume()
        # Volume of trapezoid prism = 0.5*(base+top)*height * width
        expected_vol3 = 0.5 * (p3_base + p3_top) * p3_hgt * p3_wid
        print(f"\n[Step 3 - Part3 Trapezoid] BBox: x={bb3.xlen:.5f}, y={bb3.ylen:.5f}, z={bb3.zlen:.5f}")
        print(f"[Step 3 - Part3 Trapezoid] Y range: {bb3.ymin:.5f} to {bb3.ymax:.5f}")
        print(f"[Step 3 - Part3 Trapezoid] Z range: {bb3.zmin:.5f} to {bb3.zmax:.5f}")
        print(f"[Step 3 - Part3 Trapezoid] Expected X: {p3_base:.5f} (base), top: {p3_top:.5f}")
        print(f"[Step 3 - Part3 Trapezoid] Expected Y: {p3_wid:.5f}, Z: {p3_hgt:.5f}")
        print(f"[Step 3 - Part3 Trapezoid] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Part3 Trapezoid] Faces: {part3.faces().size()}")
        x_ok = abs(bb3.xlen - p3_base) < TOL
        y_ok = abs(bb3.ylen - p3_wid) < TOL
        z_ok = abs(bb3.zlen - p3_hgt) < TOL
        print(f"[Step 3 - Part3 Trapezoid] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: x=' + str(x_ok) + ' y=' + str(y_ok) + ' z=' + str(z_ok)}")
    
        # --- Step 4: Union all three parts ---
        result = part1.union(part2).union(part3)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        print(f"\n[Step 4 - Union] BBox: x={bb.xlen:.5f}, y={bb.ylen:.5f}, z={bb.zlen:.5f}")
        print(f"[Step 4 - Union] Y range: {bb.ymin:.5f} to {bb.ymax:.5f}")
        print(f"[Step 4 - Union] Z range: {bb.zmin:.5f} to {bb.zmax:.5f}")
        print(f"[Step 4 - Union] Volume: {vol:.6f}")
        print(f"[Step 4 - Union] Expected total Z height: {p1_hgt + p2_hgt + p3_hgt:.5f}")
        print(f"[Step 4 - Union] Faces: {result.faces().size()}")
        print(f"[Step 4 - Union] Expected overall X: {p1_len:.5f} (Part1 is widest)")
        print(f"[Step 4 - Union] Expected overall Y: {p3_wid:.5f} (Part3 is widest in Y)")
        z_pass = abs(bb.zlen - (p1_hgt + p2_hgt + p3_hgt)) < TOL
        x_pass = abs(bb.xlen - p1_len) < TOL
        y_pass = abs(bb.ylen - p3_wid) < TOL
        print(f"[Step 4 - Union] {'PASS' if z_pass and x_pass and y_pass else 'MISMATCH: z=' + str(z_pass) + ' x=' + str(x_pass) + ' y=' + str(y_pass)}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Total height should be p1_hgt + p2_hgt + p3_hgt = 2.25
        total_height = p1_hgt + p2_hgt + p3_hgt
        assert abs(bb.zlen - total_height) < TOL, \
            f"Total Z height: expected {total_height}, got {bb.zlen}"
    
        # Z min should be 0 (base at origin)
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0, got {bb.zmin}"
    
        # Z max should be total_height
        assert abs(bb.zmax - total_height) < TOL, \
            f"Z max: expected {total_height}, got {bb.zmax}"
    
        # X extent: Part1 is widest (1.40217)
        assert abs(bb.xlen - p1_len) < TOL, \
            f"Overall X: expected {p1_len}, got {bb.xlen}"
    
        # Y extent: Part3 is widest in Y (p3_wid)
        assert abs(bb.ylen - p3_wid) < TOL, \
            f"Overall Y: expected {p3_wid:.6f}, got {bb.ylen:.6f}"
    
        # Volume should be approximately sum of three parts
        expected_vol_total = (p1_len * p1_wid * p1_hgt) + \
                             (p2_len * p2_wid * p2_hgt) + \
                             (0.5 * (p3_base + p3_top) * p3_hgt * p3_wid)
        assert abs(vol - expected_vol_total) / expected_vol_total < 0.02, \
            f"Total volume: expected ~{expected_vol_total:.4f}, got {vol:.4f}"
    
        # Geometric relationship checks
        assert p2_len < p1_len, \
            f"Part2 length should be < Part1 length: {p2_len} vs {p1_len}"
        assert p2_len < p3_base < p1_len, \
            f"Part3 base {p3_base} should be between {p2_len} and {p1_len}"
        assert p3_top < p3_base, \
            f"Part3 top {p3_top:.5f} should be < base {p3_base}"
        assert p3_wid > p2_wid, \
            f"Part3 Y-width {p3_wid} should be > Part2 Y-width {p2_wid}"
        assert p2_wid > p1_wid, \
            f"Part2 Y-width {p2_wid} should be > Part1 Y-width {p1_wid}"
    
        # Check symmetry: center of mass should be near x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X should be ~0, got {com.x:.5f}"
        assert abs(com.y) < TOL, f"Center of mass Y should be ~0, got {com.y:.5f}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"[Final Verification] Total volume: {vol:.6f}")
        print(f"[Final Verification] BBox: {bb.xlen:.5f} x {bb.ylen:.5f} x {bb.zlen:.5f}")
        print(f"[Final Verification] Center of mass: ({com.x:.5f}, {com.y:.5f}, {com.z:.5f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00009843/gpt_generated.stl')
