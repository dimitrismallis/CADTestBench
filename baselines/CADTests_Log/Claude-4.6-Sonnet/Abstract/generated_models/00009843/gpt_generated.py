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
        L1_x = 40.0   # Layer 1 width (X)
        L1_y = 20.0   # Layer 1 depth (Y)
        L1_z = 3.0    # Layer 1 height
    
        L2_x = 34.0   # Layer 2 width (narrower in X only)
        L2_y = 20.0   # Layer 2 depth
        L2_z = 3.0    # Layer 2 height
    
        L3_bot = 36.0  # Trapezoid bottom width (slightly > L2_x)
        L3_top = 44.0  # Trapezoid top width (wider, inverted)
        L3_y   = 20.0  # Trapezoid depth
        L3_z   = 8.0   # Trapezoid height
    
        z_base = L1_z + L2_z  # Z where trapezoid starts = 6.0
    
        # --- Step 1: Base rectangle (Layer 1) ---
        # Box centered in X and Y, starting at Z=0
        layer1 = cq.Workplane("XY").box(L1_x, L1_y, L1_z, centered=(True, True, False))
    
        # --- Debug: Step 1 ---
        bb1 = layer1.val().BoundingBox()
        vol1 = layer1.val().Volume()
        exp_vol1 = L1_x * L1_y * L1_z
        print(f"[Step 1 - Base box] BBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base box] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f}")
        print(f"[Step 1 - Base box] Volume: {vol1:.2f}, Expected: {exp_vol1:.2f}")
        print(f"[Step 1 - Base box] Faces: {layer1.faces().size()} (expected 6)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb1.xlen-L1_x)<0.01 and abs(bb1.ylen-L1_y)<0.01 and abs(bb1.zlen-L1_z)<0.01 and abs(bb1.zmin)<0.01 else 'MISMATCH'}")
    
        # --- Step 2: Second rectangle (Layer 2) ---
        # Build box at Z=0 then use Shape translate to move up by L1_z
        layer2_shape = cq.Workplane("XY").box(L2_x, L2_y, L2_z, centered=(True, True, False)).val()
        layer2_shape = layer2_shape.translate(cq.Vector(0, 0, L1_z))
    
        # --- Debug: Step 2 ---
        bb2 = layer2_shape.BoundingBox()
        vol2 = layer2_shape.Volume()
        exp_vol2 = L2_x * L2_y * L2_z
        print(f"[Step 2 - Layer 2 box] BBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Layer 2 box] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} (expected {L1_z:.1f} to {L1_z+L2_z:.1f})")
        print(f"[Step 2 - Layer 2 box] Volume: {vol2:.2f}, Expected: {exp_vol2:.2f}")
        print(f"[Step 2 - Layer 2 box] {'PASS' if abs(bb2.xlen-L2_x)<0.01 and abs(bb2.zmin-L1_z)<0.01 and abs(bb2.zmax-(L1_z+L2_z))<0.01 else 'MISMATCH'}")
    
        # --- Step 3: Inverted isosceles trapezoid (Layer 3) ---
        # Use XZ workplane (normal=Y) with origin at (0, 0, z_base)
        # Sketch in XZ plane: x is global X, y in sketch is global Z
        # Bottom edge at local y=0 (global z=z_base): from -L3_bot/2 to +L3_bot/2
        # Top edge at local y=L3_z (global z=z_base+L3_z): from -L3_top/2 to +L3_top/2
        # Extrude in Y direction (both=True, distance=L3_y/2) to center at Y=0
    
        bx = L3_bot / 2.0
        tx = L3_top / 2.0
        h  = L3_z
    
        trap_wp = cq.Workplane("XZ", origin=(0, 0, z_base))
        trap_solid = (
            trap_wp
            .moveTo(-bx, 0)
            .lineTo( bx, 0)
            .lineTo( tx, h)
            .lineTo(-tx, h)
            .close()
            .extrude(L3_y / 2.0, both=True)
        )
        trap_shape = trap_solid.val()
    
        # --- Debug: Step 3 (trapezoid alone) ---
        bb3 = trap_shape.BoundingBox()
        vol3 = trap_shape.Volume()
        exp_vol3 = 0.5 * (L3_bot + L3_top) * L3_z * L3_y
        print(f"[Step 3 - Trapezoid] BBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Trapezoid] zmin={bb3.zmin:.2f}, zmax={bb3.zmax:.2f} (expected {z_base:.1f} to {z_base+L3_z:.1f})")
        print(f"[Step 3 - Trapezoid] Volume: {vol3:.2f}, Expected: {exp_vol3:.2f}")
        print(f"[Step 3 - Trapezoid] Faces: {trap_solid.faces().size()}")
        print(f"[Step 3 - Trapezoid] {'PASS' if abs(bb3.xlen-L3_top)<0.01 and abs(bb3.ylen-L3_y)<0.01 and abs(bb3.zlen-L3_z)<0.01 and abs(bb3.zmin-z_base)<0.01 else 'MISMATCH'}")
    
        # --- Combine all three layers using Shape-level fuse ---
        solid1 = layer1.val()
        solid2 = layer2_shape
        solid3 = trap_shape
    
        combined = solid1.fuse(solid2).fuse(solid3)
        result = cq.Workplane("XY").add(combined)
    
        # --- Debug: Combined ---
        bb_c = result.val().BoundingBox()
        vol_c = result.val().Volume()
        exp_vol_total = exp_vol1 + exp_vol2 + exp_vol3
        print(f"[Combined] BBox: x={bb_c.xlen:.2f}, y={bb_c.ylen:.2f}, z={bb_c.zlen:.2f}")
        print(f"[Combined] zmin={bb_c.zmin:.2f}, zmax={bb_c.zmax:.2f}")
        print(f"[Combined] Expected: x={L3_top}, y={L1_y}, z={L1_z+L2_z+L3_z}")
        print(f"[Combined] Volume: {vol_c:.2f}, Expected ~{exp_vol_total:.2f}")
        print(f"[Combined] Faces: {result.faces().size()}")
        print(f"[Combined] {'PASS' if abs(bb_c.xlen-L3_top)<0.01 and abs(bb_c.ylen-L1_y)<0.01 and abs(bb_c.zlen-(L1_z+L2_z+L3_z))<0.01 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.1
        bb = result.val().BoundingBox()
        total_z = L1_z + L2_z + L3_z
    
        # Bounding box
        assert abs(bb.xlen - L3_top) < TOL, f"X extent: expected {L3_top}, got {bb.xlen:.4f}"
        assert abs(bb.ylen - L1_y) < TOL, f"Y extent: expected {L1_y}, got {bb.ylen:.4f}"
        assert abs(bb.zlen - total_z) < TOL, f"Z extent: expected {total_z}, got {bb.zlen:.4f}"
    
        # Z range
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0, got {bb.zmin:.4f}"
        assert abs(bb.zmax - total_z) < TOL, f"Z max: expected {total_z}, got {bb.zmax:.4f}"
    
        # Centered in X and Y
        assert abs(bb.xmin + bb.xmax) < TOL, f"X not centered: xmin={bb.xmin:.4f}, xmax={bb.xmax:.4f}"
        assert abs(bb.ymin + bb.ymax) < TOL, f"Y not centered: ymin={bb.ymin:.4f}, ymax={bb.ymax:.4f}"
    
        # Volume
        vol = result.val().Volume()
        exp_vol = L1_x*L1_y*L1_z + L2_x*L2_y*L2_z + 0.5*(L3_bot+L3_top)*L3_z*L3_y
        assert abs(vol - exp_vol) / exp_vol < 0.02, f"Volume: expected ~{exp_vol:.2f}, got {vol:.2f}"
    
        # Trapezoid top is widest at L3_top=44
        assert abs(bb.xlen - 44.0) < TOL, f"Max X width: expected 44, got {bb.xlen:.4f}"
    
        # Solid count: 1
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Face count > 6
        face_count = result.faces().size()
        assert face_count > 6, f"Expected more than 6 faces, got {face_count}"
    
        # Bottom face at z=0, width = L1_x
        bot_bb = result.faces("<Z").val().BoundingBox()
        assert abs(bot_bb.zmin - 0.0) < TOL, f"Bottom face z: expected 0, got {bot_bb.zmin:.4f}"
        assert abs(bot_bb.xlen - L1_x) < TOL, f"Bottom face X width: expected {L1_x}, got {bot_bb.xlen:.4f}"
    
        # Top face at z=total_z, width = L3_top
        top_bb = result.faces(">Z").val().BoundingBox()
        assert abs(top_bb.zmax - total_z) < TOL, f"Top face z: expected {total_z}, got {top_bb.zmax:.4f}"
        assert abs(top_bb.xlen - L3_top) < TOL, f"Top face X width: expected {L3_top}, got {top_bb.xlen:.4f}"
    
        # Structural checks
        assert L2_x < L1_x, f"Layer 2 should be narrower than Layer 1: {L2_x} < {L1_x}"
        assert L3_bot > L2_x, f"Trapezoid bottom should be wider than Layer 2: {L3_bot} > {L2_x}"
        assert L3_top > L3_bot, f"Trapezoid top should be wider than bottom: {L3_top} > {L3_bot}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] BBox: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
        print(f"[Final] Volume: {vol:.2f} (expected {exp_vol:.2f})")
        print(f"[Final] Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00009843/gpt_generated.stl')
