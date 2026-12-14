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
        prism_L = 1.0       # length (X)
        prism_W = 0.1       # width (Y)
        prism_H = 1.25      # height (Z)
    
        hole_L = 0.5        # hole length (X)
        hole_W = 0.1        # hole width (Y) — matches prism width (through hole)
        hole_H = 0.075      # hole height (Z)
        bottom_pad = 0.25   # distance from base of prism to bottom of hole
    
        # Translation offset for visualization
        tx, ty, tz = 0.5, 0.5, prism_H / 2  # shift so base sits at Z=0
    
        # --- Step 1: Create base rectangular prism (centered at origin) ---
        prism = cq.Workplane("XY").box(prism_L, prism_W, prism_H)
    
        # --- Debug: Step 1 ---
        bb = prism.val().BoundingBox()
        vol = prism.val().Volume()
        expected_vol = prism_L * prism_W * prism_H
        print(f"[Step 1 - Base Prism] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Base Prism] Expected: {prism_L} x {prism_W} x {prism_H}")
        print(f"[Step 1 - Base Prism] Volume: {vol:.6f} (expected: {expected_vol:.6f})")
        print(f"[Step 1 - Base Prism] Faces: {prism.faces().size()} (expected: 6)")
        print(f"[Step 1 - Base Prism] {'PASS' if abs(bb.xlen - prism_L) < 0.001 and abs(bb.ylen - prism_W) < 0.001 and abs(bb.zlen - prism_H) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Define hole position ---
        # Prism is centered at origin: Z ranges from -prism_H/2 to +prism_H/2
        # Bottom of prism at Z = -prism_H/2 = -0.625
        # Bottom of hole at Z = -prism_H/2 + bottom_pad = -0.625 + 0.25 = -0.375
        # Center of hole at Z = -0.375 + hole_H/2 = -0.375 + 0.0375 = -0.3375
        hole_z_bottom = -prism_H / 2 + bottom_pad
        hole_z_center = hole_z_bottom + hole_H / 2
        print(f"[Step 2 - Hole Position] Prism Z range: [{-prism_H/2:.4f}, {prism_H/2:.4f}]")
        print(f"[Step 2 - Hole Position] Hole bottom Z: {hole_z_bottom:.4f} (expected: -0.3750)")
        print(f"[Step 2 - Hole Position] Hole center Z: {hole_z_center:.4f} (expected: -0.3375)")
        print(f"[Step 2 - Hole Position] Hole X center: 0.0 (centered), Hole Y: through full width")
    
        # --- Step 3: Cut rectangular hole through the prism ---
        # The hole is centered in X (0.0), goes through full Y (use hole_W = prism_W for through cut),
        # and is positioned at hole_z_center in Z.
        # We cut using a box positioned at the hole center.
        # Use cutBlind approach: create a box cutter and subtract it.
        hole_cutter = (
            cq.Workplane("XY")
            .center(0, hole_z_center)   # move origin to hole center in XZ... 
        )
        # Better approach: use a box at the correct location and cut
        # Create the hole as a box solid and subtract
        hole_box = cq.Workplane("XY").box(hole_L, hole_W, hole_H).translate((0, 0, hole_z_center))
    
        result = prism.cut(hole_box)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = expected_vol - hole_L * hole_W * hole_H
        print(f"[Step 3 - After Hole Cut] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - After Hole Cut] Volume: {vol3:.6f} (expected: {expected_vol3:.6f})")
        print(f"[Step 3 - After Hole Cut] Faces: {result.faces().size()}")
        print(f"[Step 3 - After Hole Cut] Volume PASS: {abs(vol3 - expected_vol3) < 0.0001}")
        # Bounding box should remain same as prism (hole doesn't extend outside)
        print(f"[Step 3 - After Hole Cut] BBox unchanged: {'PASS' if abs(bb3.xlen - prism_L) < 0.001 and abs(bb3.zlen - prism_H) < 0.001 else 'MISMATCH'}")
    
        # --- Step 4: Translate for visualization ---
        # Shift so the base of the prism sits at Z=0, and center it at (0.5, 0.5) in XY
        result = result.translate((tx, ty, tz))
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol4 = result.val().Volume()
        print(f"[Step 4 - After Translation] BoundingBox: x=[{bb4.xmin:.4f},{bb4.xmax:.4f}], y=[{bb4.ymin:.4f},{bb4.ymax:.4f}], z=[{bb4.zmin:.4f},{bb4.zmax:.4f}]")
        print(f"[Step 4 - After Translation] xlen={bb4.xlen:.4f}, ylen={bb4.ylen:.4f}, zlen={bb4.zlen:.4f}")
        print(f"[Step 4 - After Translation] Volume: {vol4:.6f} (should be same as step 3: {expected_vol3:.6f})")
        print(f"[Step 4 - After Translation] Z base at 0: {'PASS' if abs(bb4.zmin) < 0.001 else 'MISMATCH'}")
        print(f"[Step 4 - After Translation] Z top at {prism_H}: {'PASS' if abs(bb4.zmax - prism_H) < 0.001 else 'MISMATCH'}")
    
        # Verify hole position after translation
        # Hole bottom should be at: tz + hole_z_bottom = 0.625 + (-0.375) = 0.25
        # Hole top should be at: tz + hole_z_bottom + hole_H = 0.25 + 0.075 = 0.325
        expected_hole_bottom_abs = tz + hole_z_bottom
        expected_hole_top_abs = expected_hole_bottom_abs + hole_H
        print(f"[Step 4 - Hole Position Check] Expected hole bottom Z: {expected_hole_bottom_abs:.4f}")
        print(f"[Step 4 - Hole Position Check] Expected hole top Z: {expected_hole_top_abs:.4f}")
    
        # Check that a point inside the hole is NOT inside the solid
        # Hole center in world coords after translation:
        hole_center_world = (tx + 0.0, ty + 0.0, tz + hole_z_center)
        solid_shape = result.val()
        point_in_hole = solid_shape.isInside(hole_center_world, tolerance=1e-4)
        print(f"[Step 4 - Hole Check] Point {hole_center_world} inside solid: {point_in_hole} (expected: False — it's in the hole)")
    
        # Check that a point in the solid body (above hole) IS inside
        point_in_solid = (tx + 0.0, ty + 0.0, tz + 0.5)  # well above hole, in solid
        is_in_solid = solid_shape.isInside(point_in_solid, tolerance=1e-4)
        print(f"[Step 4 - Solid Check] Point {point_in_solid} inside solid: {is_in_solid} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
        vol_f = result.val().Volume()
    
        # Bounding box dimensions should match prism (translation doesn't change size)
        assert abs(bb_f.xlen - prism_L) < TOL, f"X length: expected {prism_L}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - prism_W) < TOL, f"Y width: expected {prism_W}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - prism_H) < TOL, f"Z height: expected {prism_H}, got {bb_f.zlen}"
    
        # After translation: base at Z=0, top at Z=prism_H
        assert abs(bb_f.zmin) < TOL, f"Z min (base) should be 0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - prism_H) < TOL, f"Z max (top) should be {prism_H}, got {bb_f.zmax}"
    
        # X center should be at tx=0.5
        assert abs((bb_f.xmin + bb_f.xmax) / 2 - tx) < TOL, f"X center should be {tx}, got {(bb_f.xmin + bb_f.xmax)/2}"
    
        # Y center should be at ty=0.5
        assert abs((bb_f.ymin + bb_f.ymax) / 2 - ty) < TOL, f"Y center should be {ty}, got {(bb_f.ymin + bb_f.ymax)/2}"
    
        # Volume: prism minus hole
        expected_final_vol = prism_L * prism_W * prism_H - hole_L * hole_W * hole_H
        assert abs(vol_f - expected_final_vol) < TOL, f"Volume: expected {expected_final_vol:.6f}, got {vol_f:.6f}"
    
        # Hole is a through-cut in Y: check point in hole is NOT inside solid
        solid_shape_f = result.val()
        hole_center_world_f = (tx, ty, tz + hole_z_center)
        assert not solid_shape_f.isInside(hole_center_world_f, tolerance=1e-4), \
            f"Point {hole_center_world_f} should be OUTSIDE solid (in hole), but isInside returned True"
    
        # Point well above hole should be inside solid
        point_above_hole = (tx, ty, tz + 0.5)
        assert solid_shape_f.isInside(point_above_hole, tolerance=1e-4), \
            f"Point {point_above_hole} should be INSIDE solid, but isInside returned False"
    
        # Point below hole (in bottom padding region) should be inside solid
        point_below_hole = (tx, ty, tz + (-prism_H/2 + bottom_pad/2))  # midpoint of bottom padding
        assert solid_shape_f.isInside(point_below_hole, tolerance=1e-4), \
            f"Point {point_below_hole} should be INSIDE solid (bottom pad region), but isInside returned False"
    
        # Face count: a box with one rectangular cutout should have 6 + 4 extra faces = 10
        # (original 6 faces, minus 2 replaced by hole opening on front/back, plus 4 hole interior faces)
        # Actually: 6 original - 2 (front/back where hole opens) + 2 (front/back with hole) + 4 (hole interior) = 10
        # But since hole_W == prism_W, hole goes through completely, so front/back faces have rectangular cutouts
        # Face count: 6 original faces, front and back each get a rectangular hole (still planar, 1 face each with inner wire)
        # Plus 4 interior faces of the tunnel = 10 total
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count == 10, f"Face count: expected 10, got {face_count}"
    
        print("[Final] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00521025/gpt_generated.stl')
