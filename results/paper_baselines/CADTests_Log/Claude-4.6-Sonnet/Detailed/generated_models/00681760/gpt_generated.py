import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        rect_L = 0.525   # length (X)
        rect_W = 0.75    # width (Y)
        rect_H = 0.1125  # height (Z)
        trap_long  = 0.525  # longer base of trapezoid
        trap_short = 0.3    # shorter base of trapezoid
        trap_H     = 0.1125 # height of trapezoid
        extrude_W  = 0.75   # extrusion depth (Y)
    
        # --- Step 1: Rectangular block ---
        # Centered at origin: X in [-0.2625, 0.2625], Y in [-0.375, 0.375], Z in [-0.05625, 0.05625]
        rect_block = cq.Workplane("XY").box(rect_L, rect_W, rect_H)
    
        # --- Debug: Step 1 ---
        bb1 = rect_block.val().BoundingBox()
        vol1 = rect_block.val().Volume()
        expected_vol1 = rect_L * rect_W * rect_H
        print(f"[Step 1 - Rect Block] BBox: x={bb1.xlen:.4f}, y={bb1.ylen:.4f}, z={bb1.zlen:.4f}")
        print(f"[Step 1 - Rect Block] Expected: {rect_L} x {rect_W} x {rect_H}")
        print(f"[Step 1 - Rect Block] Volume: {vol1:.6f}, Expected: {expected_vol1:.6f}")
        print(f"[Step 1 - Rect Block] Faces: {rect_block.faces().size()} (expected 6)")
        print(f"[Step 1 - Rect Block] {'PASS' if abs(bb1.xlen - rect_L) < 1e-4 and abs(bb1.ylen - rect_W) < 1e-4 and abs(bb1.zlen - rect_H) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Trapezoidal prism ---
        # The trapezoid cross-section is in the XZ plane.
        # Longer base (0.525) at Z = rect_H/2 (top of rectangle, since rect is centered at Z=0)
        # Shorter base (0.3) at Z = rect_H/2 + trap_H (above rectangle)
        # Extruded in Y direction by rect_W (0.75), centered in Y.
        #
        # Trapezoid vertices in XZ plane (relative to workplane origin):
        # We'll draw the profile on the XZ plane (YZ workplane rotated).
        # Use the "XZ" workplane so X is horizontal, Z is vertical.
        # The trapezoid bottom is at z=0 in local coords, top at z=trap_H.
        # After placement, bottom aligns with top of rectangle.
    
        # Half-widths
        half_long  = trap_long  / 2   # 0.2625
        half_short = trap_short / 2   # 0.15
    
        # Build trapezoid profile on XZ plane, then extrude in Y
        # The profile bottom center will be at z = rect_H/2 (top of rect block)
        # We work in the XZ plane: x is horizontal, z is vertical
        # Profile points (in XZ plane, local coords):
        #   (-half_long, 0), (half_long, 0), (half_short, trap_H), (-half_short, trap_H)
    
        trap_prism = (
            cq.Workplane("XZ")
            .workplane(offset=-extrude_W/2)  # start at Y = -0.375
            .moveTo(-half_long, rect_H/2)
            .lineTo( half_long, rect_H/2)
            .lineTo( half_short, rect_H/2 + trap_H)
            .lineTo(-half_short, rect_H/2 + trap_H)
            .close()
            .extrude(extrude_W)
        )
    
        # --- Debug: Step 2 ---
        bb2 = trap_prism.val().BoundingBox()
        vol2 = trap_prism.val().Volume()
        # Trapezoid area = 0.5 * (long + short) * height
        trap_area = 0.5 * (trap_long + trap_short) * trap_H
        expected_vol2 = trap_area * extrude_W
        print(f"\n[Step 2 - Trap Prism] BBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Trap Prism] Expected x={trap_long:.4f}, y={extrude_W:.4f}, z={trap_H:.4f}")
        print(f"[Step 2 - Trap Prism] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Trap Prism] Faces: {trap_prism.faces().size()} (expected 6 for prism)")
        print(f"[Step 2 - Trap Prism] Z range: [{bb2.zmin:.4f}, {bb2.zmax:.4f}]")
        print(f"[Step 2 - Trap Prism] Expected Z: [{rect_H/2:.4f}, {rect_H/2 + trap_H:.4f}]")
        x_ok = abs(bb2.xlen - trap_long) < 1e-4
        y_ok = abs(bb2.ylen - extrude_W) < 1e-4
        z_ok = abs(bb2.zlen - trap_H) < 1e-4
        print(f"[Step 2 - Trap Prism] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Union the two parts ---
        result = rect_block.union(trap_prism)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol1 + expected_vol2  # no overlap since trap sits on top
        total_H = rect_H + trap_H
        print(f"\n[Step 3 - Union] BBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Union] Expected: x={rect_L:.4f}, y={rect_W:.4f}, z={total_H:.4f}")
        print(f"[Step 3 - Union] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] Z range: [{bb3.zmin:.4f}, {bb3.zmax:.4f}]")
        x_ok = abs(bb3.xlen - rect_L) < 1e-4
        y_ok = abs(bb3.ylen - rect_W) < 1e-4
        z_ok = abs(bb3.zlen - total_H) < 1e-4
        print(f"[Step 3 - Union] {'PASS' if x_ok and y_ok and z_ok else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 4: Center the result ---
        # The rect block is centered at Z=0, so Z goes from -rect_H/2 to rect_H/2.
        # The trap prism goes from rect_H/2 to rect_H/2 + trap_H.
        # Total Z range: -rect_H/2 to rect_H/2 + trap_H
        # Center Z = (-rect_H/2 + rect_H/2 + trap_H) / 2 = trap_H/2
        # To center: translate by -trap_H/2 in Z
        center_z_offset = -(bb3.zmin + bb3.zmax) / 2
        result = result.translate((0, 0, center_z_offset))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"\n[Step 4 - Centered] BBox: x={bb4.xlen:.4f}, y={bb4.ylen:.4f}, z={bb4.zlen:.4f}")
        print(f"[Step 4 - Centered] Z range: [{bb4.zmin:.4f}, {bb4.zmax:.4f}]")
        print(f"[Step 4 - Centered] Center Z: {(bb4.zmin + bb4.zmax)/2:.6f} (expected ~0)")
        print(f"[Step 4 - Centered] Volume: {vol4:.6f}")
        centered_ok = abs((bb4.zmin + bb4.zmax)/2) < 1e-6
        print(f"[Step 4 - Centered] {'PASS' if centered_ok else 'MISMATCH: not centered'}")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        # Bounding box dimensions
        assert abs(bb.xlen - rect_L) < TOL, f"X length: expected {rect_L}, got {bb.xlen}"
        assert abs(bb.ylen - rect_W) < TOL, f"Y length: expected {rect_W}, got {bb.ylen}"
        assert abs(bb.zlen - (rect_H + trap_H)) < TOL, f"Z length: expected {rect_H + trap_H}, got {bb.zlen}"
    
        # Centered in X and Y (both rect and trap are centered)
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2}"
        assert abs((bb.zmin + bb.zmax) / 2) < TOL, f"Z center: expected 0, got {(bb.zmin + bb.zmax)/2}"
    
        # Volume check
        trap_area = 0.5 * (trap_long + trap_short) * trap_H
        expected_vol = rect_L * rect_W * rect_H + trap_area * extrude_W
        assert abs(vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected {expected_vol:.6f}, got {vol:.6f}"
    
        # Face count: rect block has 6 faces, trapezoid prism has 6 faces,
        # but they share a face (the top of the rect = bottom of trap), so union gives fewer.
        # The shared face merges: 6 + 6 - 2 (shared faces removed) = 10, but the
        # trapezoid's bottom is narrower than the rect top, so the rect top face splits.
        # Expect: 2 end caps (Y faces) + 4 sides of trap + 2 sides of rect + 1 bottom + partial top = ~10-12
        face_count = result.faces().size()
        print(f"\n[Final] Face count: {face_count}")
        assert face_count >= 8, f"Face count too low: {face_count}"
    
        # Planar faces only (no cylinders)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Unexpected cylindrical faces: {cyl_faces}"
    
        # The bottom face should be at z = -total_H/2
        expected_zmin = -(rect_H + trap_H) / 2
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
    
        # The top face should be at z = +total_H/2
        expected_zmax = (rect_H + trap_H) / 2
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
    
        print(f"\n[Final] All assertions PASSED")
        print(f"[Final] Object: {rect_L} x {rect_W} x {rect_H + trap_H:.4f} (centered)")
        print(f"[Final] Volume: {vol:.6f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00681760/gpt_generated.stl')
