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
        base_length = 200.0   # very long
        base_width  = 40.0
        base_height = 5.0     # slight extrusion
    
        cutout_length = base_length / 4   # 50 mm = 1/4 of base length
        cutout_width  = 15.0              # narrower than base width
        cutout_height = base_height       # cut through full height
    
        # Cutout position: bottom-right corner
        # Base spans X: -100 to +100, Y: -20 to +20
        # "Bottom right" → near +X edge, near -Y edge
        # Place cutout so its right edge aligns with base right edge (+X=+100)
        # and its bottom edge aligns with base bottom edge (-Y=-20)
        # Cutout center X = 100 - cutout_length/2 = 100 - 25 = 75
        # Cutout center Y = -20 + cutout_width/2 = -20 + 7.5 = -12.5
        cutout_cx = (base_length / 2) - (cutout_length / 2)   # 75
        cutout_cy = -(base_width / 2) + (cutout_width / 2)    # -12.5
    
        # --- Step 1: Create the base long rectangle extruded slightly ---
        base = (
            cq.Workplane("XY")
            .rect(base_length, base_width)
            .extrude(base_height)
        )
    
        # --- Debug: Step 1 ---
        bb1 = base.val().BoundingBox()
        vol1 = base.val().Volume()
        expected_vol1 = base_length * base_width * base_height
        print(f"[Step 1 - Base] BoundingBox: x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f}")
        print(f"[Step 1 - Base] Expected:    x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 1 - Base] Volume: {vol1:.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected: 6 for a box)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb1.xlen - base_length) < 0.01 and abs(bb1.ylen - base_width) < 0.01 and abs(bb1.zlen - base_height) < 0.01 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the rectangular cutout at bottom-right ---
        # We work on the top face (>Z), place a rectangle at the cutout center,
        # then cut through all (cutThruAll)
        result = (
            base
            .faces(">Z").workplane()
            .center(cutout_cx, cutout_cy)
            .rect(cutout_length, cutout_width)
            .cutThruAll()
        )
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cutout_vol = cutout_length * cutout_width * cutout_height
        expected_vol2 = expected_vol1 - cutout_vol
        print(f"\n[Step 2 - Cutout] BoundingBox: x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f}")
        print(f"[Step 2 - Cutout] Expected BB: x={base_length:.2f}, y={base_width:.2f}, z={base_height:.2f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.2f} (expected: ~{expected_vol2:.2f})")
        print(f"[Step 2 - Cutout] Cutout volume removed: {cutout_vol:.2f}")
        print(f"[Step 2 - Cutout] Faces: {result.faces().size()} (expected: 10 for box with 1 rectangular cutout)")
        print(f"[Step 2 - Cutout] Planar faces: {result.faces('%Plane').size()}")
        # Verify bounding box unchanged (cutout is inside the base)
        bb_ok = (abs(bb2.xlen - base_length) < 0.01 and
                 abs(bb2.ylen - base_width) < 0.01 and
                 abs(bb2.zlen - base_height) < 0.01)
        print(f"[Step 2 - Cutout] BB unchanged: {'PASS' if bb_ok else 'MISMATCH'}")
        vol_ok = abs(vol2 - expected_vol2) < 0.5
        print(f"[Step 2 - Cutout] Volume check: {'PASS' if vol_ok else 'MISMATCH'}")
    
        # Verify cutout is at the right location using isInside
        solid = result.val()
        # Point inside the cutout (should NOT be inside the solid)
        cutout_test_pt = (cutout_cx, cutout_cy, base_height / 2)
        inside_cutout = solid.isInside(cutout_test_pt)
        print(f"[Step 2 - Cutout] Point in cutout region {cutout_test_pt}: isInside={inside_cutout} (expected: False)")
        # Point in the solid (left side, center Y, mid Z) — should be inside
        solid_test_pt = (-80.0, 0.0, base_height / 2)
        inside_solid = solid.isInside(solid_test_pt)
        print(f"[Step 2 - Cutout] Point in solid region {solid_test_pt}: isInside={inside_solid} (expected: True)")
    
        # --- Final object verification ---
        TOL = 0.01
        bb = result.val().BoundingBox()
    
        # Bounding box should match base dimensions (cutout is interior)
        assert abs(bb.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb.xlen}"
        assert abs(bb.ylen - base_width) < TOL, \
            f"Y width: expected {base_width}, got {bb.ylen}"
        assert abs(bb.zlen - base_height) < TOL, \
            f"Z height: expected {base_height}, got {bb.zlen}"
    
        # Volume: base minus cutout
        expected_final_vol = base_length * base_width * base_height - cutout_length * cutout_width * cutout_height
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) < 1.0, \
            f"Volume: expected ~{expected_final_vol:.2f}, got {actual_vol:.2f}"
    
        # Face count: a box with one rectangular through-cutout has 10 planar faces
        # (6 original - 1 top partial - 1 bottom partial + 4 cutout walls + 2 new top/bottom pieces)
        # Actually: 6 original faces, top and bottom each get a notch → 2 extra faces each
        # = 6 + 2 (top split) + 2 (bottom split) + 4 (cutout walls) - 2 (removed top/bottom over cutout)
        # Simpler: count planar faces
        n_planar = result.faces("%Plane").size()
        assert n_planar >= 8, \
            f"Planar faces: expected >= 8, got {n_planar}"
    
        # Cutout region should NOT be inside the solid
        assert not result.val().isInside(cutout_test_pt), \
            f"Cutout region point {cutout_test_pt} should be outside solid"
    
        # Solid region should be inside
        assert result.val().isInside(solid_test_pt), \
            f"Solid region point {solid_test_pt} should be inside solid"
    
        # Cutout is 1/4 the length of the base
        assert abs(cutout_length - base_length / 4) < TOL, \
            f"Cutout length should be 1/4 of base: expected {base_length/4}, got {cutout_length}"
    
        # Cutout is on the right side: its center X should be positive (right half)
        assert cutout_cx > 0, \
            f"Cutout center X should be positive (right side), got {cutout_cx}"
    
        # Cutout is on the bottom side: its center Y should be negative (bottom half)
        assert cutout_cy < 0, \
            f"Cutout center Y should be negative (bottom side), got {cutout_cy}"
    
        print("\n[Final] All assertions passed.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_abstract_22/generation_20260226_181424/generated_models/00997068/gpt_generated.stl')
