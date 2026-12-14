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
        stem_width   = 10.0   # X dimension of vertical stem
        stem_height  = 60.0   # Y dimension of vertical stem
        extrude_depth = 5.0   # Z extrusion depth (same for both parts)
    
        # Crossbar: same "width" as stem (10mm), length ~1/4 of stem height = 15mm
        crossbar_length = stem_height / 4.0   # 15mm horizontal span
        crossbar_width  = stem_width           # 10mm (same as stem width)
    
        # Crossbar positioned near the top of the stem
        # Stem Y: 0 to 60 (centered=False approach, or centered at Y=30)
        # We'll build in absolute coords using centered=False for clarity
        # Stem: X: -5 to 5, Y: 0 to 60
        # Crossbar: X: -7.5 to 7.5, Y: 50 to 60 (top 10mm of stem)
    
        # --- Step 1: Create the vertical stem rectangle and extrude ---
        # Stem centered at (0, 30, 0), dimensions 10 x 60 x 5
        stem = (
            cq.Workplane("XY")
            .center(0, stem_height / 2.0)   # move origin to center of stem
            .rect(stem_width, stem_height)
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 1 ---
        bb1 = stem.val().BoundingBox()
        vol1 = stem.val().Volume()
        expected_vol1 = stem_width * stem_height * extrude_depth
        print(f"[Step 1 - Stem] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Stem] Expected:    x={stem_width:.2f}, y={stem_height:.2f}, z={extrude_depth:.2f}")
        print(f"[Step 1 - Stem] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Stem] Faces: {stem.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Stem] {'PASS' if abs(bb1.xlen - stem_width) < 0.01 and abs(bb1.ylen - stem_height) < 0.01 and abs(bb1.zlen - extrude_depth) < 0.01 else 'MISMATCH: stem dimensions wrong'}")
    
        # --- Step 2: Create the horizontal crossbar rectangle and extrude ---
        # Crossbar: 15mm wide (X) x 10mm tall (Y), positioned at Y=50 to Y=60
        # Center of crossbar in Y: 50 + 10/2 = 55
        crossbar_y_center = stem_height - crossbar_width / 2.0  # 60 - 5 = 55
        crossbar_x_center = 0.0
    
        crossbar = (
            cq.Workplane("XY")
            .center(crossbar_x_center, crossbar_y_center)
            .rect(crossbar_length, crossbar_width)
            .extrude(extrude_depth)
        )
    
        # --- Debug: Step 2 ---
        bb2 = crossbar.val().BoundingBox()
        vol2 = crossbar.val().Volume()
        expected_vol2 = crossbar_length * crossbar_width * extrude_depth
        print(f"[Step 2 - Crossbar] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Crossbar] Expected:    x={crossbar_length:.2f}, y={crossbar_width:.2f}, z={extrude_depth:.2f}")
        print(f"[Step 2 - Crossbar] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Crossbar] Faces: {crossbar.faces().size()} (expected: 6 for a box)")
        print(f"[Step 2 - Crossbar] {'PASS' if abs(bb2.xlen - crossbar_length) < 0.01 and abs(bb2.ylen - crossbar_width) < 0.01 and abs(bb2.zlen - extrude_depth) < 0.01 else 'MISMATCH: crossbar dimensions wrong'}")
    
        # --- Step 3: Union the stem and crossbar ---
        result = stem.union(crossbar)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        # The crossbar overlaps with the top of the stem (same Y range: 50-60, same X range: -5 to 5)
        # Overlap volume: stem_width x crossbar_width x extrude_depth = 10 x 10 x 5 = 500
        overlap_vol = stem_width * crossbar_width * extrude_depth
        expected_vol3 = expected_vol1 + expected_vol2 - overlap_vol
        print(f"[Step 3 - Union] BoundingBox: x={bb3.xlen:.2f}, y={bb3.ylen:.2f}, z={bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Expected:    x={crossbar_length:.2f}, y={stem_height:.2f}, z={extrude_depth:.2f}")
        print(f"[Step 3 - Union] Volume: {vol3:.2f} (expected ~{expected_vol3:.2f})")
        print(f"[Step 3 - Union] Faces: {result.faces().size()}")
        bb_x_ok = abs(bb3.xlen - crossbar_length) < 0.01
        bb_y_ok = abs(bb3.ylen - stem_height) < 0.01
        bb_z_ok = abs(bb3.zlen - extrude_depth) < 0.01
        print(f"[Step 3 - Union] {'PASS' if bb_x_ok and bb_y_ok and bb_z_ok else 'MISMATCH: union bounding box wrong'}")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # Bounding box checks
        bb = result.val().BoundingBox()
        assert abs(bb.xlen - crossbar_length) < TOL, \
            f"X extent: expected {crossbar_length:.2f}, got {bb.xlen:.2f}"
        assert abs(bb.ylen - stem_height) < TOL, \
            f"Y extent: expected {stem_height:.2f}, got {bb.ylen:.2f}"
        assert abs(bb.zlen - extrude_depth) < TOL, \
            f"Z extent: expected {extrude_depth:.2f}, got {bb.zlen:.2f}"
    
        # Volume check: stem + crossbar - overlap
        overlap_vol = stem_width * crossbar_width * extrude_depth
        expected_total_vol = (stem_width * stem_height * extrude_depth) + \
                             (crossbar_length * crossbar_width * extrude_depth) - \
                             overlap_vol
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.05, \
            f"Volume: expected ~{expected_total_vol:.2f}, got {actual_vol:.2f}"
    
        # The crossbar should be near the top: check that the union extends to Y=60
        assert abs(bb.ymax - stem_height) < TOL, \
            f"Y max: expected {stem_height:.2f}, got {bb.ymax:.2f}"
    
        # The union should start at Y=0 (bottom of stem)
        assert abs(bb.ymin - 0.0) < TOL, \
            f"Y min: expected 0.0, got {bb.ymin:.2f}"
    
        # Z should start at 0 and end at extrude_depth
        assert abs(bb.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb.zmin:.2f}"
        assert abs(bb.zmax - extrude_depth) < TOL, \
            f"Z max: expected {extrude_depth:.2f}, got {bb.zmax:.2f}"
    
        # The crossbar is wider than the stem in X
        assert crossbar_length > stem_width, \
            f"Crossbar length {crossbar_length} should be > stem width {stem_width}"
    
        # Crossbar length is ~1/4 of stem height
        ratio = crossbar_length / stem_height
        assert abs(ratio - 0.25) < 0.05, \
            f"Crossbar/stem ratio: expected ~0.25, got {ratio:.3f}"
    
        # The object should be a single solid (union)
        assert result.solids().size() == 1, \
            f"Expected 1 solid, got {result.solids().size()}"
    
        print("\n[Final Verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00998300/gpt_generated.stl')
