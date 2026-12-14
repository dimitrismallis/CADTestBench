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
        base_length = 1.48234    # X direction
        base_width  = 0.413495   # Y direction
        height      = 0.039009   # Z direction
    
        # Right cutout
        rc_length   = 0.147465   # X extent
        rc_width    = 0.183609   # Y extent (cuts from one Y edge)
        rc_offset   = 0.115044   # distance from right edge (X)
    
        # Left cutout
        lc_length   = 0.320737   # X extent (should be ~3x rc_length: 3*0.147465=0.442395, but given as 0.320737)
        lc_width    = 0.187173   # Y extent
        lc_offset   = 0.101171   # distance from left edge (X)
    
        # Translation
        tx = 0.008832
        tz = height / 2.0
    
        # --- Step 1: Build the base 2D profile as a sketch with cutouts ---
        # Base rectangle centered at origin in XY plane
        # X: from -base_length/2 to +base_length/2
        # Y: from -base_width/2  to +base_width/2
    
        half_l = base_length / 2.0
        half_w = base_width  / 2.0
    
        # Right cutout center:
        # Right edge of cutout is at: half_l - rc_offset
        # Left  edge of cutout is at: half_l - rc_offset - rc_length
        # Center X of right cutout:
        rc_cx = half_l - rc_offset - rc_length / 2.0
        # The cutout cuts from the bottom Y edge (or top — pick bottom: -Y side)
        # Center Y of right cutout (cuts from -Y edge inward):
        rc_cy = -half_w + rc_width / 2.0
    
        # Left cutout center:
        # Left edge of cutout is at: -half_l + lc_offset
        # Right edge of cutout is at: -half_l + lc_offset + lc_length
        # Center X of left cutout:
        lc_cx = -half_l + lc_offset + lc_length / 2.0
        # The cutout cuts from the bottom Y edge (same side):
        lc_cy = -half_w + lc_width / 2.0
    
        print(f"[Params] Base: {base_length} x {base_width} x {height}")
        print(f"[Params] Right cutout center: ({rc_cx:.6f}, {rc_cy:.6f}), size: {rc_length} x {rc_width}")
        print(f"[Params] Left  cutout center: ({lc_cx:.6f}, {lc_cy:.6f}), size: {lc_length} x {lc_width}")
    
        # --- Step 2: Create base box and subtract cutouts ---
        base = cq.Workplane("XY").box(base_length, base_width, height)
    
        # --- Debug: Step 2 ---
        bb = base.val().BoundingBox()
        print(f"[Step 2 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 2 - Base box] Expected: {base_length} x {base_width} x {height}")
        vol_base = base_length * base_width * height
        print(f"[Step 2 - Base box] Volume: {base.val().Volume():.8f} (expected: {vol_base:.8f})")
        print(f"[Step 2 - Base box] {'PASS' if abs(bb.xlen - base_length) < 0.001 and abs(bb.ylen - base_width) < 0.001 and abs(bb.zlen - height) < 0.001 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 3: Subtract right cutout ---
        # Right cutout: positioned rc_offset from right edge, cuts from -Y side
        right_cut = cq.Workplane("XY").box(rc_length, rc_width, height).translate((rc_cx, rc_cy, 0))
    
        result = base.cut(right_cut)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol_rc = rc_length * rc_width * height
        vol_after_rc = vol_base - vol_rc
        print(f"[Step 3 - Right cutout] BoundingBox: x={bb3.xlen:.6f}, y={bb3.ylen:.6f}, z={bb3.zlen:.6f}")
        print(f"[Step 3 - Right cutout] Volume: {result.val().Volume():.8f} (expected ~{vol_after_rc:.8f})")
        print(f"[Step 3 - Right cutout] {'PASS' if abs(result.val().Volume() - vol_after_rc) < 0.0001 else 'MISMATCH: volume wrong'}")
    
        # --- Step 4: Subtract left cutout ---
        left_cut = cq.Workplane("XY").box(lc_length, lc_width, height).translate((lc_cx, lc_cy, 0))
    
        result = result.cut(left_cut)
    
        # --- Debug: Step 4 ---
        bb4 = result.val().BoundingBox()
        vol_lc = lc_length * lc_width * height
        vol_after_lc = vol_after_rc - vol_lc
        print(f"[Step 4 - Left cutout] BoundingBox: x={bb4.xlen:.6f}, y={bb4.ylen:.6f}, z={bb4.zlen:.6f}")
        print(f"[Step 4 - Left cutout] Volume: {result.val().Volume():.8f} (expected ~{vol_after_lc:.8f})")
        print(f"[Step 4 - Left cutout] {'PASS' if abs(result.val().Volume() - vol_after_lc) < 0.0001 else 'MISMATCH: volume wrong'}")
    
        # --- Step 5: Translate the object ---
        # +tx in X, +tz in Z (center vertically = move up by half height)
        result = result.translate((tx, 0, tz))
    
        # --- Debug: Step 5 ---
        bb5 = result.val().BoundingBox()
        print(f"[Step 5 - Translated] BoundingBox:")
        print(f"  X: [{bb5.xmin:.6f}, {bb5.xmax:.6f}] len={bb5.xlen:.6f}")
        print(f"  Y: [{bb5.ymin:.6f}, {bb5.ymax:.6f}] len={bb5.ylen:.6f}")
        print(f"  Z: [{bb5.zmin:.6f}, {bb5.zmax:.6f}] len={bb5.zlen:.6f}")
        expected_xmin = -half_l + tx
        expected_xmax =  half_l + tx
        expected_zmin = 0.0
        expected_zmax = height
        print(f"[Step 5 - Translated] Expected X: [{expected_xmin:.6f}, {expected_xmax:.6f}]")
        print(f"[Step 5 - Translated] Expected Z: [{expected_zmin:.6f}, {expected_zmax:.6f}]")
        print(f"[Step 5 - Translated] Volume: {result.val().Volume():.8f} (expected ~{vol_after_lc:.8f})")
        x_ok = abs(bb5.xmin - expected_xmin) < 0.001 and abs(bb5.xmax - expected_xmax) < 0.001
        z_ok = abs(bb5.zmin - expected_zmin) < 0.001 and abs(bb5.zmax - expected_zmax) < 0.001
        print(f"[Step 5 - Translated] {'PASS' if x_ok and z_ok else 'MISMATCH: translation wrong'}")
    
        # --- Final object verification ---
        TOL = 0.001
        bb_f = result.val().BoundingBox()
    
        # Bounding box checks
        assert abs(bb_f.xlen - base_length) < TOL, \
            f"X length: expected {base_length}, got {bb_f.xlen}"
        assert abs(bb_f.ylen - base_width) < TOL, \
            f"Y width: expected {base_width}, got {bb_f.ylen}"
        assert abs(bb_f.zlen - height) < TOL, \
            f"Z height: expected {height}, got {bb_f.zlen}"
    
        # X position after translation
        assert abs(bb_f.xmin - (-half_l + tx)) < TOL, \
            f"X min: expected {-half_l + tx:.6f}, got {bb_f.xmin:.6f}"
        assert abs(bb_f.xmax - ( half_l + tx)) < TOL, \
            f"X max: expected { half_l + tx:.6f}, got {bb_f.xmax:.6f}"
    
        # Z position: should start at 0 and end at height
        assert abs(bb_f.zmin - 0.0) < TOL, \
            f"Z min: expected 0.0, got {bb_f.zmin:.6f}"
        assert abs(bb_f.zmax - height) < TOL, \
            f"Z max: expected {height:.6f}, got {bb_f.zmax:.6f}"
    
        # Volume check
        expected_vol = vol_base - vol_rc - vol_lc
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 0.01, \
            f"Volume: expected ~{expected_vol:.8f}, got {actual_vol:.8f}"
    
        # Face count: base box has 6 faces, each rectangular cutout adds faces
        # Each cutout on the edge adds: removes 1 face portion, adds 3 new faces (2 sides + 1 bottom)
        # Exact count depends on geometry; just check it's more than 6
        face_count = result.faces().size()
        print(f"[Final] Face count: {face_count}")
        assert face_count > 6, f"Face count should be > 6 (cutouts add faces), got {face_count}"
    
        print(f"[Final] All assertions PASSED")
        print(f"[Final] Volume: {actual_vol:.8f}")
        print(f"[Final] BBox: x=[{bb_f.xmin:.6f},{bb_f.xmax:.6f}] y=[{bb_f.ymin:.6f},{bb_f.ymax:.6f}] z=[{bb_f.zmin:.6f},{bb_f.zmax:.6f}]")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00999126/gpt_generated.stl')
