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
        L = 0.337772   # length in X
        W = 0.75       # width in Y
        H = 0.021792   # height in Z (extrusion depth)
        margin = 0.01816  # margin on sides (X) and top (Y)
    
        # Cutout dimensions
        cut_x = L - 2 * margin          # 0.337772 - 2*0.01816 = 0.301452
        cut_y = W - margin              # 0.75 - 0.01816 = 0.73184 (open at bottom of Y)
    
        print(f"[Params] L={L}, W={W}, H={H}, margin={margin}")
        print(f"[Params] cut_x={cut_x:.6f}, cut_y={cut_y:.6f}")
    
        # --- Step 1: Create the full rectangular base ---
        base = cq.Workplane("XY").box(L, W, H)
    
        # --- Debug: Step 1 ---
        bb = base.val().BoundingBox()
        vol = base.val().Volume()
        expected_vol = L * W * H
        print(f"[Step 1 - Base] BBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base] Expected: {L:.6f} x {W:.6f} x {H:.6f}")
        print(f"[Step 1 - Base] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Base] Faces: {base.faces().size()} (expected 6)")
        print(f"[Step 1 - Base] {'PASS' if abs(bb.xlen - L) < 1e-4 and abs(bb.ylen - W) < 1e-4 and abs(bb.zlen - H) < 1e-4 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the U-shape by subtracting a rectangle from center-top ---
        # The box is centered at origin, so:
        #   X ranges from -L/2 to +L/2
        #   Y ranges from -W/2 to +W/2
        # Cutout: centered in X, open at bottom (min Y), margin at top (max Y)
        # Cutout center in Y: from -W/2 (bottom) up to (W/2 - margin)
        # Cutout Y span = cut_y = W - margin
        # Cutout center Y = -W/2 + cut_y/2 = -W/2 + (W - margin)/2
        cut_center_y = -W/2 + cut_y/2
        print(f"[Step 2] Cutout center Y: {cut_center_y:.6f}")
        print(f"[Step 2] Cutout spans Y: {-W/2:.6f} to {-W/2 + cut_y:.6f}")
        print(f"[Step 2] Top margin check: {W/2 - (-W/2 + cut_y):.6f} (should be {margin:.6f})")
    
        # Create the cutout box (full height to cut through)
        cutout = cq.Workplane("XY").box(cut_x, cut_y, H * 2)  # H*2 to ensure full cut
    
        # Move cutout to correct Y position (centered in X, offset in Y)
        cutout = cutout.translate((0, cut_center_y, 0))
    
        # Subtract cutout from base
        result = base.cut(cutout)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        # Expected volume = base volume - cutout volume
        expected_cut_vol = cut_x * cut_y * H
        expected_vol2 = expected_vol - expected_cut_vol
        print(f"[Step 2 - U-shape] BBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - U-shape] Volume: {vol2:.8f}, Expected: {expected_vol2:.8f}")
        print(f"[Step 2 - U-shape] Faces: {result.faces().size()}")
        print(f"[Step 2 - U-shape] BBox X match: {'PASS' if abs(bb2.xlen - L) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - U-shape] BBox Y match: {'PASS' if abs(bb2.ylen - W) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - U-shape] BBox Z match: {'PASS' if abs(bb2.zlen - H) < 1e-4 else 'MISMATCH'}")
        vol_diff = abs(vol2 - expected_vol2) / expected_vol2
        print(f"[Step 2 - U-shape] Volume match: {'PASS' if vol_diff < 0.01 else f'MISMATCH diff={vol_diff:.4f}'}")
    
        # --- Debug: Verify U-shape geometry ---
        # Check that the cutout is open at the bottom (min Y face should be gone)
        # The U-shape should have: bottom bar + two side arms
        # Check isInside for key points
        solid = result.val()
        # Point inside left arm (should be inside)
        left_arm_pt = (-L/2 + margin/2, 0, 0)
        right_arm_pt = (L/2 - margin/2, 0, 0)
        center_pt = (0, 0, 0)  # should be outside (in the cutout)
        top_bar_pt = (0, W/2 - margin/2, 0)  # should be inside (top bar)
        bottom_open_pt = (0, -W/2 + cut_y/2, 0)  # should be outside (in cutout)
    
        print(f"[Step 2 - U-shape] Left arm point inside: {solid.isInside(left_arm_pt)} (expected True)")
        print(f"[Step 2 - U-shape] Right arm point inside: {solid.isInside(right_arm_pt)} (expected True)")
        print(f"[Step 2 - U-shape] Center cutout point inside: {solid.isInside(center_pt)} (expected False)")
        print(f"[Step 2 - U-shape] Top bar point inside: {solid.isInside(top_bar_pt)} (expected True)")
    
        # --- Final object verification ---
        TOL = 1e-4
        bb_final = result.val().BoundingBox()
    
        # Bounding box should match original base dimensions
        assert abs(bb_final.xlen - L) < TOL, f"X length: expected {L}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - W) < TOL, f"Y width: expected {W}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - H) < TOL, f"Z height: expected {H}, got {bb_final.zlen}"
    
        # Volume check: base - cutout
        expected_final_vol = L * W * H - cut_x * cut_y * H
        actual_vol = result.val().Volume()
        assert abs(actual_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Volume: expected ~{expected_final_vol:.8f}, got {actual_vol:.8f}"
    
        # U-shape should have more than 6 faces (the cutout adds faces)
        face_count = result.faces().size()
        assert face_count > 6, f"Face count should be > 6 for U-shape, got {face_count}"
    
        # Structural checks: arms and top bar should be solid, center should be void
        solid_final = result.val()
        assert solid_final.isInside((-L/2 + margin/2, 0, 0)), "Left arm should be solid"
        assert solid_final.isInside((L/2 - margin/2, 0, 0)), "Right arm should be solid"
        assert solid_final.isInside((0, W/2 - margin/2, 0)), "Top bar should be solid"
        assert not solid_final.isInside((0, 0, 0)), "Center cutout should be void"
    
        # Margin checks: top margin should be intact
        assert solid_final.isInside((0, W/2 - margin * 0.5, 0)), \
            "Top margin region should be solid"
    
        print(f"\n[Final] All assertions passed!")
        print(f"[Final] U-shape: L={bb_final.xlen:.6f}, W={bb_final.ylen:.6f}, H={bb_final.zlen:.6f}")
        print(f"[Final] Volume: {actual_vol:.8f}")
        print(f"[Final] Faces: {face_count}")
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00672098/gpt_generated.stl')
