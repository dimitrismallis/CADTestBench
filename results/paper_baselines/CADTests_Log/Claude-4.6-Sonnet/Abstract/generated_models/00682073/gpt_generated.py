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
        base_length = 60.0   # X dimension (larger side)
        base_width  = 20.0   # Y dimension (depth)
        base_height = 30.0   # Z dimension (height)
    
        # Cutout: larger side ~2/3 of base_length
        cut_length  = base_length * (2.0 / 3.0)   # = 40.0
        cut_width   = base_width                   # = 20.0 (full depth, open front/back)
        cut_depth   = 20.0                         # how deep the cutout goes from top
    
        # --- Step 1: Create the base rectangular block ---
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * base_height
        print(f"[Step 1 - Base block] BoundingBox: x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f}")
        print(f"[Step 1 - Base block] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base block] Volume: {vol:.2f} (expected: {expected_vol:.2f})")
        print(f"[Step 1 - Base block] Faces: {result.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base block] {'PASS' if abs(bb.xlen - base_length) < 0.01 and abs(bb.ylen - base_width) < 0.01 and abs(bb.zlen - base_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the cutout sketch on the top face ---
        # The cutout is centered in X, spans full Y (depth), cut downward from top
        # We place a rectangle of size cut_length x cut_width on the top face
        # centered at (0, 0) in the workplane (which is centered on the top face)
        result = (
            result
            .faces(">Z")           # select top face
            .workplane()           # workplane at top face
            .rect(cut_length, cut_width)   # centered rectangle (40 x 20)
            .cutBlind(-cut_depth)  # cut downward (negative = into the solid)
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = expected_vol - (cut_length * cut_width * cut_depth)
        face_count = result.faces().size()
        cyl_faces  = result.faces("%Cylinder").size()
        print(f"[Step 2 - Cutout] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cutout] Expected BB: x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Cutout] Face count: {face_count}")
        print(f"[Step 2 - Cutout] Cylindrical faces: {cyl_faces} (expected: 0 — no holes)")
        print(f"[Step 2 - Cutout] BB PASS: {'PASS' if abs(bb2.xlen - base_length) < 0.01 and abs(bb2.ylen - base_width) < 0.01 and abs(bb2.zlen - base_height) < 0.01 else 'MISMATCH: bounding box wrong'}")
        print(f"[Step 2 - Cutout] Volume PASS: {'PASS' if abs(vol2 - expected_vol2) < 0.1 else 'MISMATCH: volume wrong'}")
    
        # --- Debug: U-shape geometry checks ---
        # The U-shape should have:
        # - Two vertical legs on left and right
        # - A horizontal base at the bottom
        # Check that a point inside the cutout is NOT inside the solid
        # Cutout center is at (0, 0, base_height/2 - cut_depth/2 + cut_depth/2)
        # i.e., the cutout occupies z from (base_height/2 - cut_depth) to base_height/2
        # = z from 5 to 15 (in world coords, since box is centered at z=0, top is at z=15)
        # Actually box centered: z goes from -15 to +15, top at +15
        # Cutout goes from z=+15 down to z=+15-20 = z=-5
        # So cutout occupies z in [-5, 15], x in [-20, 20], y in [-10, 10]
        # A point inside the cutout: (0, 0, 5) — should be OUTSIDE the solid
        shape = result.val()
        pt_in_cutout  = (0.0, 0.0, 5.0)    # inside the cutout region
        pt_in_leg     = (-25.0, 0.0, 0.0)  # inside the left leg
        pt_in_base    = (0.0, 0.0, -12.0)  # inside the bottom base
        print(f"[Step 2 - U-check] Point in cutout {pt_in_cutout} isInside: {shape.isInside(pt_in_cutout)} (expected: False)")
        print(f"[Step 2 - U-check] Point in left leg {pt_in_leg} isInside: {shape.isInside(pt_in_leg)} (expected: True)")
        print(f"[Step 2 - U-check] Point in base {pt_in_base} isInside: {shape.isInside(pt_in_base)} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.1
    
        # 1. Bounding box should still match the original block (cutout is internal/top-open)
        bb_f = result.val().BoundingBox()
        assert abs(bb_f.xlen - base_length) < TOL, \
            f"X dimension: expected {base_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - base_width) < TOL, \
            f"Y dimension: expected {base_width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - base_height) < TOL, \
            f"Z dimension: expected {base_height}, got {bb_f.zlen}"
    
        # 2. Volume: base minus cutout
        vol_f = result.val().Volume()
        expected_vol_f = base_length * base_width * base_height - cut_length * cut_width * cut_depth
        assert abs(vol_f - expected_vol_f) < TOL, \
            f"Volume: expected {expected_vol_f:.2f}, got {vol_f:.2f}"
    
        # 3. No cylindrical faces (no holes)
        assert result.faces("%Cylinder").size() == 0, \
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # 4. U-shape geometry: point inside cutout should be outside solid
        shape_f = result.val()
        assert not shape_f.isInside(pt_in_cutout), \
            f"Point {pt_in_cutout} should be outside (in cutout), but isInside returned True"
    
        # 5. U-shape geometry: points in legs and base should be inside solid
        assert shape_f.isInside(pt_in_leg), \
            f"Point {pt_in_leg} should be inside left leg, but isInside returned False"
        assert shape_f.isInside(pt_in_base), \
            f"Point {pt_in_base} should be inside base, but isInside returned False"
    
        # 6. The cutout's larger side is ~2/3 of the base's larger side
        ratio = cut_length / base_length
        assert abs(ratio - 2.0/3.0) < 0.01, \
            f"Cutout ratio: expected ~{2/3:.4f}, got {ratio:.4f}"
    
        # 7. Face count: U-shape should have more than 6 faces (cutout adds faces)
        face_count_f = result.faces().size()
        assert face_count_f > 6, \
            f"Face count: expected > 6 for U-shape, got {face_count_f}"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] Base: {base_length} x {base_width} x {base_height}")
        print(f"[Final] Cutout: {cut_length} x {cut_width} x {cut_depth} (ratio={ratio:.4f})")
        print(f"[Final] Volume: {vol_f:.2f} (expected: {expected_vol_f:.2f})")
        print(f"[Final] Faces: {face_count_f}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00682073/gpt_generated.stl')
