import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        base_length = 0.9375   # X
        base_width  = 1.5      # Y
        base_height = 0.375    # Z
    
        l_arm1_length = 0.234375   # width of vertical arm of L (X direction)
        l_arm1_height = 0.328125   # height of L extrusion / vertical arm Y extent
        l_arm2_length = base_length  # full length of horizontal arm (X direction)
        # The horizontal arm width (Y) = base_width - l_arm1_height
        l_arm2_width  = base_width - l_arm1_height  # 1.5 - 0.328125 = 1.171875
    
        l_extrude_height = l_arm1_height  # extrude the L upward by 0.328125
    
        # Translation: move entire structure up by half base height
        translate_z = base_height / 2  # 0.1875
    
        # Pre-compute L-shape area correctly:
        # L = full horizontal arm (base_length x l_arm2_width) + vertical arm stub (l_arm1_length x l_arm1_height)
        l_area = (base_length * l_arm2_width) + (l_arm1_length * l_arm1_height)
        print(f"[Params] l_area = {base_length} * {l_arm2_width} + {l_arm1_length} * {l_arm1_height}")
        print(f"[Params] l_area = {base_length * l_arm2_width:.6f} + {l_arm1_length * l_arm1_height:.6f} = {l_area:.6f}")
    
        # --- Step 1: Base block ---
        base = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol_base = base_length * base_width * base_height
        print(f"\n[Step 1 - Base block] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base block] Expected: {base_length} x {base_width} x {base_height}")
        print(f"[Step 1 - Base block] Volume: {vol:.6f}, Expected: {expected_vol_base:.6f}")
        print(f"[Step 1 - Base block] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen - base_length) < 0.001 and abs(bb.ylen - base_width) < 0.001 and abs(bb.zlen - base_height) < 0.001 else 'MISMATCH'}")
    
        # --- Step 2: Build L-shaped profile on top of base block ---
        # The base box is centered at origin, so top face is at z = base_height/2 = 0.1875
        # The L-shape is aligned to one corner of the rectangle.
        #
        # L-shape vertices (in local workplane coords, origin at center of top face):
        # Full footprint: X from -base_length/2 to +base_length/2
        #                 Y from -base_width/2  to +base_width/2
        #
        # The L-shape:
        #   - Horizontal arm: full X extent (0.9375), Y from -base_width/2 to (-base_width/2 + l_arm2_width)
        #   - Vertical arm: X from -base_length/2 to (-base_length/2 + l_arm1_length)
        #     Y from (-base_width/2 + l_arm2_width) to +base_width/2
        #
        x0 = -base_length / 2          # -0.46875
        x1 = x0 + l_arm1_length        # -0.46875 + 0.234375 = -0.234375
        x2 = base_length / 2           # +0.46875
    
        y0 = -base_width / 2           # -0.75
        y1 = y0 + l_arm2_width         # -0.75 + 1.171875 = 0.421875
        y2 = base_width / 2            # +0.75
    
        print(f"\n[Step 2 - L-shape params]")
        print(f"  x0={x0:.6f}, x1={x1:.6f}, x2={x2:.6f}")
        print(f"  y0={y0:.6f}, y1={y1:.6f}, y2={y2:.6f}")
        print(f"  l_arm2_width = {l_arm2_width:.6f}")
        print(f"  Horizontal arm: X=[{x0:.4f},{x2:.4f}], Y=[{y0:.4f},{y1:.4f}]")
        print(f"  Vertical arm:   X=[{x0:.4f},{x1:.4f}], Y=[{y1:.4f},{y2:.4f}]")
    
        # L-shape polygon (6 vertices):
        l_pts = [
            (x0, y0),   # bottom-left
            (x2, y0),   # bottom-right
            (x2, y1),   # step inner-right
            (x1, y1),   # step inner corner
            (x1, y2),   # top of vertical arm (right edge)
            (x0, y2),   # top-left
        ]
    
        print(f"[Step 2 - L-shape] Polygon vertices: {l_pts}")
    
        # Build the L-shape on top of the base block
        l_block = (
            base
            .faces(">Z").workplane()
            .moveTo(l_pts[0][0], l_pts[0][1])
            .lineTo(l_pts[1][0], l_pts[1][1])
            .lineTo(l_pts[2][0], l_pts[2][1])
            .lineTo(l_pts[3][0], l_pts[3][1])
            .lineTo(l_pts[4][0], l_pts[4][1])
            .lineTo(l_pts[5][0], l_pts[5][1])
            .close()
            .extrude(l_extrude_height)
        )
    
        # --- Debug: Step 2 ---
        bb2 = l_block.val().BoundingBox()
        vol2 = l_block.val().Volume()
        # Correct expected volume = base vol + L-shape area * l_extrude_height
        expected_vol2 = expected_vol_base + l_area * l_extrude_height
        print(f"\n[Step 2 - L-block extruded]")
        print(f"  BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"  Expected Z height: {base_height + l_extrude_height:.6f}")
        print(f"  Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"  Faces: {l_block.faces().size()}")
        print(f"  XY check: {'PASS' if abs(bb2.xlen - base_length) < 0.001 and abs(bb2.ylen - base_width) < 0.001 else 'MISMATCH: XY dims'}")
        print(f"  Z check: {'PASS' if abs(bb2.zlen - (base_height + l_extrude_height)) < 0.001 else 'MISMATCH: Z height'}")
        print(f"  Vol check: {'PASS' if abs(vol2 - expected_vol2) / expected_vol2 < 0.01 else 'MISMATCH: volume'}")
    
        # --- Step 3: Translate vertically by half the base block height ---
        result = l_block.translate((0, 0, translate_z))
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # After translation by +translate_z = +0.1875:
        # Original zmin = -base_height/2 = -0.1875 → new zmin = 0.0
        # Original zmax = base_height/2 + l_extrude_height = 0.1875 + 0.328125 = 0.515625 → new zmax = 0.703125
        expected_zmin = 0.0
        expected_zmax = base_height + l_extrude_height  # 0.703125
        print(f"\n[Step 3 - Translated]")
        print(f"  BBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"  zmin={bb3.zmin:.6f} (expected ~{expected_zmin:.6f})")
        print(f"  zmax={bb3.zmax:.6f} (expected ~{expected_zmax:.6f})")
        print(f"  Volume: {vol3:.6f} (should be same as step 2: {vol2:.6f})")
        print(f"  {'PASS' if abs(bb3.zmin - expected_zmin) < 0.001 and abs(bb3.zmax - expected_zmax) < 0.001 else 'MISMATCH: Z position'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        # Bounding box checks
        assert abs(bb3.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb3.xlen}"
        assert abs(bb3.ylen - base_width) < TOL, \
            f"Y width: expected {base_width}, got {bb3.ylen}"
        assert abs(bb3.zlen - (base_height + l_extrude_height)) < TOL, \
            f"Z height: expected {base_height + l_extrude_height}, got {bb3.zlen}"
    
        # Z position after translation: bottom at 0, top at base_height + l_extrude_height
        assert abs(bb3.zmin - 0.0) < TOL, \
            f"zmin: expected 0.0, got {bb3.zmin}"
        assert abs(bb3.zmax - (base_height + l_extrude_height)) < TOL, \
            f"zmax: expected {base_height + l_extrude_height}, got {bb3.zmax}"
    
        # Volume check: base vol + L-shape area * l_extrude_height
        expected_total_vol = expected_vol_base + l_area * l_extrude_height
        print(f"\n[Final] Expected total volume: {expected_total_vol:.6f}")
        print(f"[Final] Actual volume: {vol3:.6f}")
        assert abs(vol3 - expected_total_vol) / expected_total_vol < 0.01, \
            f"Volume: expected ~{expected_total_vol:.6f}, got {vol3:.6f}"
    
        # Face count check
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count >= 8, \
            f"Face count: expected >= 8 for L-shaped solid, got {face_count}"
    
        # After translation, the structure occupies:
        # Base block: z from 0 to base_height (0 to 0.375)
        # L-block:    z from base_height to base_height + l_extrude_height (0.375 to 0.703125)
        l_block_zmin = base_height                          # 0.375
        l_block_zmax = base_height + l_extrude_height       # 0.703125
        l_block_zmid = (l_block_zmin + l_block_zmax) / 2   # 0.5390625
    
        # Check that the L-shape notch exists:
        # Notch region: X in (x1, x2), Y in (y1, y2), Z in L-block portion
        notch_x = (x1 + x2) / 2   # 0.1171875
        notch_y = (y1 + y2) / 2   # 0.5859375
        notch_z = l_block_zmid     # 0.5390625
        notch_point = (notch_x, notch_y, notch_z)
        solid_shape = result.val()
        is_inside_notch = solid_shape.isInside(notch_point)
        print(f"[Final] Notch point {notch_point} isInside: {is_inside_notch} (expected False)")
        assert not is_inside_notch, \
            f"Notch point {notch_point} should be OUTSIDE the solid (L-shape notch)"
    
        # Check that a point in the horizontal arm IS inside
        arm_x = 0.0                        # center X of horizontal arm
        arm_y = (y0 + y1) / 2              # -0.1640625 (center Y of horizontal arm)
        arm_z = l_block_zmid               # 0.5390625
        arm_point = (arm_x, arm_y, arm_z)
        is_inside_arm = solid_shape.isInside(arm_point)
        print(f"[Final] Arm point {arm_point} isInside: {is_inside_arm} (expected True)")
        assert is_inside_arm, \
            f"Arm point {arm_point} should be INSIDE the solid (horizontal arm)"
    
        # Check that a point in the vertical arm IS inside
        vert_x = (x0 + x1) / 2            # -0.3515625 (center X of vertical arm)
        vert_y = (y1 + y2) / 2            # 0.5859375 (center Y of vertical arm)
        vert_z = l_block_zmid             # 0.5390625
        vert_point = (vert_x, vert_y, vert_z)
        is_inside_vert = solid_shape.isInside(vert_point)
        print(f"[Final] Vertical arm point {vert_point} isInside: {is_inside_vert} (expected True)")
        assert is_inside_vert, \
            f"Vertical arm point {vert_point} should be INSIDE the solid (vertical arm)"
    
        # Check that a point in the base block IS inside
        base_point = (0.0, 0.0, base_height / 2)  # 0.1875 — middle of base block after translation
        is_inside_base = solid_shape.isInside(base_point)
        print(f"[Final] Base point {base_point} isInside: {is_inside_base} (expected True)")
        assert is_inside_base, \
            f"Base point {base_point} should be INSIDE the solid (base block)"
    
        print("\n[Final] All assertions PASSED!")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998012/gpt_generated.stl')
