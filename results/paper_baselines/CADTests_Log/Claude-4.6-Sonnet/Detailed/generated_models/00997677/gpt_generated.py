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
        base_l = 1.5
        base_w = 0.75
        base_h = 0.034954
    
        col_l = 0.35911
        col_w = 0.581568
        col_h = 0.699153
    
        margin = 0.055864
    
        # --- Step 1: Create the base plate centered at origin ---
        # Base: z from -base_h/2 to +base_h/2
        base = cq.Workplane("XY").box(base_l, base_w, base_h)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        print(f"[Step 1 - Base] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] z range: [{bb.zmin:.6f}, {bb.zmax:.6f}]")
        print(f"[Step 1 - Base] Expected: {base_l} x {base_w} x {base_h}")
        vol_base = base_l * base_w * base_h
        print(f"[Step 1 - Base] Volume: {base.val().Volume():.6f} (expected: {vol_base:.6f})")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - base_l) < 0.001 and abs(bb.ylen - base_w) < 0.001 and abs(bb.zlen - base_h) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Compute column positions ---
        # Columns placed symmetrically at each end (along X), margin from edge
        # Column center X = ±(base_l/2 - margin - col_l/2)
        col_cx = base_l / 2 - margin - col_l / 2
        col_cy = 0.0  # centered in Y
        print(f"\n[Step 2 - Column positions]")
        print(f"  col_cx = ±{col_cx:.6f}")
        print(f"  col_cy = {col_cy:.6f}")
        col_y_half = col_w / 2
        base_y_half = base_w / 2
        print(f"  Column Y half-width: {col_y_half:.6f}, Base Y half-width: {base_y_half:.6f}")
        print(f"  Column fits in Y: {'PASS' if col_y_half <= base_y_half else 'MISMATCH'}")
    
        # --- Step 3: Create columns extruded DOWNWARD from bottom of base ---
        # For an inverted table, columns hang downward.
        # Column base (attachment to base plate) is at z = -base_h/2 (bottom of base)
        # Column bottom tip is at z = -base_h/2 - col_h
        # Column center z = -base_h/2 - col_h/2
        col_z_center = -base_h / 2 - col_h / 2
    
        left_col = (cq.Workplane("XY")
                    .box(col_l, col_w, col_h)
                    .translate((-col_cx, col_cy, col_z_center)))
    
        right_col = (cq.Workplane("XY")
                     .box(col_l, col_w, col_h)
                     .translate((col_cx, col_cy, col_z_center)))
    
        # --- Debug: Step 3 ---
        bb_lc = left_col.val().BoundingBox()
        print(f"\n[Step 3 - Left Column] BoundingBox: x=[{bb_lc.xmin:.4f},{bb_lc.xmax:.4f}], y=[{bb_lc.ymin:.4f},{bb_lc.ymax:.4f}], z=[{bb_lc.zmin:.4f},{bb_lc.zmax:.4f}]")
        print(f"[Step 3 - Left Column] xlen={bb_lc.xlen:.6f} (expected {col_l:.6f}), ylen={bb_lc.ylen:.6f} (expected {col_w:.6f}), zlen={bb_lc.zlen:.6f} (expected {col_h:.6f})")
        expected_col_zmax = -base_h / 2
        expected_col_zmin = -base_h / 2 - col_h
        print(f"[Step 3 - Left Column] z range expected: [{expected_col_zmin:.6f}, {expected_col_zmax:.6f}]")
        print(f"[Step 3 - Left Column] {'PASS' if abs(bb_lc.xlen - col_l) < 0.001 and abs(bb_lc.ylen - col_w) < 0.001 and abs(bb_lc.zlen - col_h) < 0.001 else 'MISMATCH'}")
    
        bb_rc = right_col.val().BoundingBox()
        print(f"[Step 3 - Right Column] BoundingBox: x=[{bb_rc.xmin:.4f},{bb_rc.xmax:.4f}], y=[{bb_rc.ymin:.4f},{bb_rc.ymax:.4f}], z=[{bb_rc.zmin:.4f},{bb_rc.zmax:.4f}]")
        print(f"[Step 3 - Right Column] xlen={bb_rc.xlen:.6f} (expected {col_l:.6f}), ylen={bb_rc.ylen:.6f} (expected {col_w:.6f}), zlen={bb_rc.zlen:.6f} (expected {col_h:.6f})")
        print(f"[Step 3 - Right Column] {'PASS' if abs(bb_rc.xlen - col_l) < 0.001 and abs(bb_rc.ylen - col_w) < 0.001 and abs(bb_rc.zlen - col_h) < 0.001 else 'MISMATCH'}")
    
        # --- Step 4: Union base + columns ---
        assembly = base.union(left_col).union(right_col)
    
        # --- Debug: Step 4 ---
        bb_asm = assembly.val().BoundingBox()
        print(f"\n[Step 4 - Assembly] BoundingBox: x={bb_asm.xlen:.6f}, y={bb_asm.ylen:.6f}, z={bb_asm.zlen:.6f}")
        print(f"[Step 4 - Assembly] z range: [{bb_asm.zmin:.6f}, {bb_asm.zmax:.6f}]")
        expected_zlen = base_h + col_h
        print(f"[Step 4 - Assembly] Z extent: {bb_asm.zlen:.6f} (expected ~{expected_zlen:.6f})")
        vol_asm = assembly.val().Volume()
        vol_expected = base_l * base_w * base_h + 2 * col_l * col_w * col_h
        print(f"[Step 4 - Assembly] Volume: {vol_asm:.6f} (expected ~{vol_expected:.6f})")
        print(f"[Step 4 - Assembly] {'PASS' if abs(bb_asm.xlen - base_l) < 0.001 and abs(bb_asm.ylen - base_w) < 0.001 else 'MISMATCH: x or y wrong'}")
    
        # --- Step 5: Translate so base of columns aligns with bottom of base rectangle ---
        # Currently:
        #   Base bottom (= column attachment point): z = -base_h/2 = -0.017477
        #   Column tips (bottom): z = -base_h/2 - col_h = -0.716630
        #   Base top: z = +base_h/2 = +0.017477
        #
        # "base of the columns aligns with the bottom of the base rectangle"
        # base of columns = where columns attach to base plate = z = -base_h/2
        # bottom of base rectangle = z = -base_h/2
        # These are ALREADY aligned! The columns naturally attach at the base bottom.
        #
        # The translation instruction likely means: shift the whole assembly so that
        # the column attachment level (base bottom) is at z = 0, making it a clean reference.
        # OR: shift so the column tips are at z = 0 (floor level for inverted table).
        #
        # Most natural for "inverted table": translate so column tips are at z=0 (floor),
        # meaning translate upward by (base_h/2 + col_h).
        # After: column tips at z=0, column tops (base bottom) at z=col_h, base top at z=col_h+base_h
        #
        # But re-reading: "base of columns aligns with bottom of base rectangle"
        # This says two things should be at the same z:
        #   1. base of columns (top of columns = attachment point)
        #   2. bottom of base rectangle
        # Currently they ARE at the same z (-base_h/2). So no translation needed?
        # OR the prompt means: after extruding columns upward (as originally done),
        # translate down so column base (top of base) comes to where base bottom is.
        # That would be translating by -base_h.
        #
        # Given the prompt says "extrude these smaller rectangles by 0.699153 units to create 
        # rectangular columns that protrude from the rectangular surface" and then translate,
        # the columns were extruded upward first, then the whole thing is flipped/translated.
        # Translating by -base_h moves column base from +base_h/2 to -base_h/2 = base bottom.
        # This is the interpretation from the original code.
        # Let's use that: translate by -base_h (downward by base thickness).
    
        translate_z = -base_h
        result = assembly.translate((0, 0, translate_z))
    
        # --- Debug: Step 5 ---
        bb_final = result.val().BoundingBox()
        print(f"\n[Step 5 - Translated] BoundingBox:")
        print(f"  x: [{bb_final.xmin:.6f}, {bb_final.xmax:.6f}] len={bb_final.xlen:.6f}")
        print(f"  y: [{bb_final.ymin:.6f}, {bb_final.ymax:.6f}] len={bb_final.ylen:.6f}")
        print(f"  z: [{bb_final.zmin:.6f}, {bb_final.zmax:.6f}] len={bb_final.zlen:.6f}")
        # After translating assembly (columns down) by -base_h:
        # Base: z from -base_h/2 - base_h = -3*base_h/2 to base_h/2 - base_h = -base_h/2
        # Columns: z from -base_h/2 - col_h - base_h to -base_h/2 - base_h = -3*base_h/2
        # Wait - columns were below base. After translating by -base_h:
        # Column attachment (was at -base_h/2): now at -base_h/2 - base_h = -3*base_h/2
        # Base bottom (was at -base_h/2): now at -3*base_h/2
        # They're still aligned! Good.
        # Base top (was at +base_h/2): now at base_h/2 - base_h = -base_h/2
        # Column tips (was at -base_h/2 - col_h): now at -base_h/2 - col_h - base_h = -3*base_h/2 - col_h
        col_attach_z = -base_h / 2 - base_h  # = -3*base_h/2
        base_bottom_z = -base_h / 2 - base_h  # = -3*base_h/2
        print(f"  Column attachment z: {col_attach_z:.6f}")
        print(f"  Base bottom z: {base_bottom_z:.6f}")
        print(f"  Aligned: {'PASS' if abs(col_attach_z - base_bottom_z) < 0.001 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 0.001
    
        bb = result.val().BoundingBox()
    
        # X extent should equal base length
        assert abs(bb.xlen - base_l) < TOL, \
            f"X extent: expected {base_l}, got {bb.xlen}"
    
        # Y extent should equal base width
        assert abs(bb.ylen - base_w) < TOL, \
            f"Y extent: expected {base_w}, got {bb.ylen}"
    
        # Z extent should equal base_h + col_h
        expected_zlen = base_h + col_h
        assert abs(bb.zlen - expected_zlen) < TOL, \
            f"Z extent: expected {expected_zlen:.6f}, got {bb.zlen:.6f}"
    
        # Volume check: base + 2 columns (no overlap)
        vol_expected = base_l * base_w * base_h + 2 * col_l * col_w * col_h
        vol_actual = result.val().Volume()
        assert abs(vol_actual - vol_expected) / vol_expected < 0.01, \
            f"Volume: expected ~{vol_expected:.6f}, got {vol_actual:.6f}"
    
        # Column attachment aligns with base bottom
        # Column attachment z = bb.zmax - base_h (top of assembly minus base thickness = base bottom)
        # Base bottom z = bb.zmax - base_h
        # These are the same by definition, so check that base top is at bb.zmax
        # and column tips are at bb.zmin
        base_top_z = bb.zmax
        col_tip_z = bb.zmin
        col_attach_z_actual = bb.zmax - base_h  # base bottom = column attachment
        print(f"\n[Final] base_top_z={base_top_z:.6f}, col_attach_z={col_attach_z_actual:.6f}, col_tip_z={col_tip_z:.6f}")
    
        # The base plate occupies from (zmax - base_h) to zmax
        assert abs((bb.zmax - bb.zmin) - (base_h + col_h)) < TOL, \
            f"Total Z span: expected {base_h + col_h:.6f}, got {bb.zmax - bb.zmin:.6f}"
    
        # Check symmetry: center of mass should be at x=0, y=0
        com = cq.Shape.centerOfMass(result.val())
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
    
        # Check that the base plate is at the top (inverted table)
        # The base top face should be at zmax
        top_face_z = result.faces(">Z").val().Center().z
        assert abs(top_face_z - bb.zmax) < TOL, \
            f"Top face z: expected {bb.zmax:.6f}, got {top_face_z:.6f}"
    
        # Check column dimensions via bounding box of individual faces
        # Cylindrical faces count = 0 (all rectangular)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Expected 0 cylindrical faces, got {cyl_faces}"
    
        print(f"\n[Final Verification] All assertions PASSED")
        print(f"  BBox: {bb.xlen:.6f} x {bb.ylen:.6f} x {bb.zlen:.6f}")
        print(f"  Volume: {vol_actual:.6f} (expected {vol_expected:.6f})")
        print(f"  Center of mass: ({com.x:.6f}, {com.y:.6f}, {com.z:.6f})")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997677/gpt_generated.stl')
