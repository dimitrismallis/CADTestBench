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
        stem_x = 0.036      # stem length (X)
        stem_y = 0.0135     # stem width (Y)
        stem_z = 0.9        # stem height (Z)
    
        bar_x = 0.24        # crossbar length (X)
        bar_y = 0.0135      # crossbar width (Y)
        bar_z = 0.036       # crossbar extrusion height (Z)
    
        # Crossbar bottom is at Z = stem_z - 0.15 - bar_z = 0.9 - 0.15 - 0.036 = 0.714
        # Wait: "0.15 meters below the top" means the TOP of the crossbar is 0.15m below the top of the stem
        # So crossbar top at Z = stem_z - 0.15 = 0.75m
        # Crossbar bottom at Z = 0.75 - bar_z = 0.75 - 0.036 = 0.714m
        crossbar_top_z = stem_z - 0.15       # 0.75m
        crossbar_bot_z = crossbar_top_z - bar_z  # 0.714m
    
        # --- Step 1: Create the vertical stem ---
        # Box centered at origin: X in [-0.018, 0.018], Y in [-0.00675, 0.00675], Z in [0, 0.9]
        stem = (
            cq.Workplane("XY")
            .box(stem_x, stem_y, stem_z, centered=(True, True, False))
        )
    
        # --- Debug: Step 1 ---
        bb = stem.val().BoundingBox()
        vol = stem.val().Volume()
        expected_vol = stem_x * stem_y * stem_z
        print(f"[Step 1 - Stem] BoundingBox: x={bb.xlen:.4f}, y={bb.ylen:.4f}, z={bb.zlen:.4f}")
        print(f"[Step 1 - Stem] Expected: x={stem_x}, y={stem_y}, z={stem_z}")
        print(f"[Step 1 - Stem] Volume: {vol:.6f}, Expected: {expected_vol:.6f}")
        print(f"[Step 1 - Stem] Faces: {stem.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Stem] {'PASS' if abs(bb.xlen - stem_x) < 1e-5 and abs(bb.ylen - stem_y) < 1e-5 and abs(bb.zlen - stem_z) < 1e-5 else 'MISMATCH: stem dimensions wrong'}")
    
        # --- Step 2: Create the horizontal crossbar ---
        # Crossbar: 0.24m (X) x 0.0135m (Y) x 0.036m (Z)
        # Centered in X (same center as stem), same Y center as stem
        # Bottom at Z = crossbar_bot_z = 0.714m
        crossbar = (
            cq.Workplane("XY")
            .workplane(offset=crossbar_bot_z)
            .box(bar_x, bar_y, bar_z, centered=(True, True, False))
        )
    
        # --- Debug: Step 2 ---
        bb2 = crossbar.val().BoundingBox()
        vol2 = crossbar.val().Volume()
        expected_vol2 = bar_x * bar_y * bar_z
        print(f"[Step 2 - Crossbar] BoundingBox: x={bb2.xlen:.4f}, y={bb2.ylen:.4f}, z={bb2.zlen:.4f}")
        print(f"[Step 2 - Crossbar] Expected: x={bar_x}, y={bar_y}, z={bar_z}")
        print(f"[Step 2 - Crossbar] Volume: {vol2:.6f}, Expected: {expected_vol2:.6f}")
        print(f"[Step 2 - Crossbar] Z range: [{bb2.zmin:.4f}, {bb2.zmax:.4f}]")
        print(f"[Step 2 - Crossbar] Expected Z range: [{crossbar_bot_z:.4f}, {crossbar_top_z:.4f}]")
        print(f"[Step 2 - Crossbar] Faces: {crossbar.faces().size()} (expected 6 for a box)")
        print(f"[Step 2 - Crossbar] {'PASS' if abs(bb2.xlen - bar_x) < 1e-5 and abs(bb2.ylen - bar_y) < 1e-5 and abs(bb2.zlen - bar_z) < 1e-5 else 'MISMATCH: crossbar dimensions wrong'}")
    
        # --- Step 3: Union the stem and crossbar ---
        result = stem.union(crossbar)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # Overlap volume between stem and crossbar (stem is 0.036 wide in X, crossbar is 0.24 wide in X)
        # Overlap in X: stem is [-0.018, 0.018], crossbar is [-0.12, 0.12] -> overlap = stem_x = 0.036
        # Overlap in Y: both are [-0.00675, 0.00675] -> overlap = stem_y = 0.0135
        # Overlap in Z: crossbar_bot_z to crossbar_top_z -> overlap = bar_z = 0.036
        overlap_vol = stem_x * stem_y * bar_z
        expected_vol3 = expected_vol + expected_vol2 - overlap_vol
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.4f}, y={bb3.ylen:.4f}, z={bb3.zlen:.4f}")
        print(f"[Step 3 - Union] Expected overall: x={bar_x}, y={stem_y}, z={stem_z}")
        print(f"[Step 3 - Union] Volume: {vol3:.6f}, Expected: {expected_vol3:.6f}")
        print(f"[Step 3 - Union] Overlap volume: {overlap_vol:.6f}")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        print(f"[Step 3 - Union] {'PASS' if abs(bb3.xlen - bar_x) < 1e-4 and abs(bb3.ylen - stem_y) < 1e-4 and abs(bb3.zlen - stem_z) < 1e-4 else 'MISMATCH: union bounding box wrong'}")
        print(f"[Step 3 - Union] Volume check: {'PASS' if abs(vol3 - expected_vol3) < 1e-7 else 'MISMATCH: volume wrong'}")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box checks
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - bar_x) < TOL, f"Overall X: expected {bar_x}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - stem_y) < TOL, f"Overall Y: expected {stem_y}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - stem_z) < TOL, f"Overall Z: expected {stem_z}, got {bb_f.zlen}"
    
        # Z extents
        assert abs(bb_f.zmin) < TOL, f"Z min: expected 0, got {bb_f.zmin}"
        assert abs(bb_f.zmax - stem_z) < TOL, f"Z max: expected {stem_z}, got {bb_f.zmax}"
    
        # X extents (crossbar is centered, so -0.12 to 0.12)
        assert abs(bb_f.xmin - (-bar_x / 2)) < TOL, f"X min: expected {-bar_x/2}, got {bb_f.xmin}"
        assert abs(bb_f.xmax - (bar_x / 2)) < TOL, f"X max: expected {bar_x/2}, got {bb_f.xmax}"
    
        # Volume check
        vol_f = result.val().Volume()
        overlap_vol = stem_x * stem_y * bar_z
        expected_vol_f = (stem_x * stem_y * stem_z) + (bar_x * bar_y * bar_z) - overlap_vol
        assert abs(vol_f - expected_vol_f) / expected_vol_f < 0.01, \
            f"Volume: expected ~{expected_vol_f:.6f}, got {vol_f:.6f}"
    
        # The crossbar should be present: check that at Z=0.73 (inside crossbar), X=0.1 is inside the solid
        # (0.1 is within crossbar X range [-0.12, 0.12] but outside stem X range [-0.018, 0.018])
        test_point_in_bar = cq.Vector(0.1, 0.0, 0.73)
        assert result.val().isInside(test_point_in_bar), \
            f"Point {test_point_in_bar} should be inside crossbar but is not"
    
        # Check that at Z=0.5 (stem only), X=0.1 is outside the solid
        test_point_outside_stem = cq.Vector(0.1, 0.0, 0.5)
        assert not result.val().isInside(test_point_outside_stem), \
            f"Point {test_point_outside_stem} should be outside stem but is inside"
    
        # Check that the stem is present at Z=0.5, X=0.0
        test_point_in_stem = cq.Vector(0.0, 0.0, 0.5)
        assert result.val().isInside(test_point_in_stem), \
            f"Point {test_point_in_stem} should be inside stem but is not"
    
        # Check crossbar top is at 0.75m
        assert abs(bb_f.zmax - stem_z) < TOL, f"Stem top: expected {stem_z}, got {bb_f.zmax}"
    
        # Verify crossbar Z position using a line intersection
        faces_at_crossbar_top = result.val().facesIntersectedByLine(
            (0.1, 0.0, 0.76), (0, 0, 1)
        )
        print(f"[Final] Faces intersected by vertical line through crossbar at x=0.1: {len(faces_at_crossbar_top)}")
    
        print("[Final] All assertions passed!")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00998300/gpt_generated.stl')
