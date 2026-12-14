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
        # Base rectangle dimensions
        base_length = 0.74801   # X direction (long dimension)
        base_width  = 0.00875   # Y direction (short/thin dimension)
        base_height = 0.03125   # Z direction
    
        # Cutout dimensions
        cut_width   = 0.1625    # X direction
        cut_height  = 0.0125    # Z direction (partial depth from bottom)
        cut_offset  = 0.01875   # from left (X_min) edge
    
        # --- Step 1: Create base rectangular box ---
        # Box centered at origin by default:
        # X: -base_length/2 to +base_length/2
        # Y: -base_width/2  to +base_width/2
        # Z: -base_height/2 to +base_height/2
        result = cq.Workplane("XY").box(base_length, base_width, base_height)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        expected_vol = base_length * base_width * base_height
        print(f"[Step 1 - Base box] BoundingBox: x={bb.xlen:.6f}, y={bb.ylen:.6f}, z={bb.zlen:.6f}")
        print(f"[Step 1 - Base box] Expected:    x={base_length:.6f}, y={base_width:.6f}, z={base_height:.6f}")
        print(f"[Step 1 - Base box] Volume: {vol:.8f}, Expected: {expected_vol:.8f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} (expected 6 for a box)")
        print(f"[Step 1 - Base box] {'PASS' if abs(bb.xlen - base_length) < 1e-5 and abs(bb.ylen - base_width) < 1e-5 and abs(bb.zlen - base_height) < 1e-5 else 'MISMATCH: dimensions wrong'}")
    
        # --- Step 2: Create the rectangular cutout ---
        # The cutout is at the bottom (Z_min side) of the base box.
        # It is positioned cut_offset from the left (X_min) edge.
        # Cutout: width=cut_width (X), height=cut_height (Z), full depth through Y.
        #
        # Base box X range: [-base_length/2, +base_length/2]
        # Left edge X_min = -base_length/2
        # Cutout X start = X_min + cut_offset = -base_length/2 + cut_offset
        # Cutout X end   = X_min + cut_offset + cut_width
        # Cutout Z range: from Z_min to Z_min + cut_height
        # Z_min = -base_height/2
        # Cutout Z start = -base_height/2
        # Cutout Z end   = -base_height/2 + cut_height
        #
        # Cutout box center:
        cut_x_center = -base_length/2 + cut_offset + cut_width/2
        cut_z_center = -base_height/2 + cut_height/2
        cut_y_center = 0.0  # centered in Y (full depth through)
    
        # Create the cutout as a box and subtract it
        cutout = cq.Workplane("XY").box(cut_width, base_width + 0.001, cut_height)
        cutout = cutout.translate((cut_x_center, cut_y_center, cut_z_center))
    
        result = result.cut(cutout)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        cut_vol = cut_width * base_width * cut_height
        expected_vol2 = expected_vol - cut_vol
        print(f"\n[Step 2 - Cutout] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f}")
        print(f"[Step 2 - Cutout] Expected BB: x={base_length:.6f}, y={base_width:.6f}, z={base_height:.6f}")
        print(f"[Step 2 - Cutout] Volume: {vol2:.8f}")
        print(f"[Step 2 - Cutout] Expected volume (approx): {expected_vol2:.8f}")
        print(f"[Step 2 - Cutout] Volume reduction: {vol - vol2:.8f} (expected ~{cut_vol:.8f})")
        print(f"[Step 2 - Cutout] Faces: {result.faces().size()} (expected > 6 due to cutout)")
        print(f"[Step 2 - Cutout] Cutout center X: {cut_x_center:.6f}, Z: {cut_z_center:.6f}")
        print(f"[Step 2 - Cutout] Cutout X range: [{-base_length/2 + cut_offset:.6f}, {-base_length/2 + cut_offset + cut_width:.6f}]")
        print(f"[Step 2 - Cutout] Cutout Z range: [{-base_height/2:.6f}, {-base_height/2 + cut_height:.6f}]")
        # Check cutout is ~1/4 of base_length
        ratio = cut_width / base_length
        print(f"[Step 2 - Cutout] Cutout width / base_length = {ratio:.4f} (expected ~0.25)")
        print(f"[Step 2 - Cutout] BB unchanged: {'PASS' if abs(bb2.xlen - base_length) < 1e-4 and abs(bb2.ylen - base_width) < 1e-4 and abs(bb2.zlen - base_height) < 1e-4 else 'MISMATCH'}")
        print(f"[Step 2 - Cutout] Volume reduced: {'PASS' if vol2 < vol else 'MISMATCH: volume not reduced'}")
    
        # --- Debug: Verify cutout position with isInside ---
        solid = result.val()
        # Point inside the cutout region (should NOT be inside the solid)
        cutout_interior_pt = (cut_x_center, 0.0, cut_z_center)
        # Point above the cutout (should be inside the solid)
        above_cutout_pt = (cut_x_center, 0.0, 0.0)
        print(f"\n[Step 2 - isInside check]")
        print(f"  Point at cutout center {cutout_interior_pt}: isInside={solid.isInside(cutout_interior_pt)} (expected False)")
        print(f"  Point above cutout {above_cutout_pt}: isInside={solid.isInside(above_cutout_pt)} (expected True)")
    
        # --- Final object verification ---
        TOL = 1e-4
    
        # Bounding box should remain the same as the base box (cutout doesn't extend beyond)
        bb_final = result.val().BoundingBox()
        assert abs(bb_final.xlen - base_length) < TOL, \
            f"Final X length: expected {base_length}, got {bb_final.xlen}"
        assert abs(bb_final.ylen - base_width) < TOL, \
            f"Final Y width: expected {base_width}, got {bb_final.ylen}"
        assert abs(bb_final.zlen - base_height) < TOL, \
            f"Final Z height: expected {base_height}, got {bb_final.zlen}"
    
        # Volume should be reduced by the cutout
        final_vol = result.val().Volume()
        cut_vol_exact = cut_width * base_width * cut_height
        expected_final_vol = base_length * base_width * base_height - cut_vol_exact
        assert final_vol < base_length * base_width * base_height, \
            f"Volume should be less than solid box: {final_vol} vs {base_length * base_width * base_height}"
        assert abs(final_vol - expected_final_vol) / expected_final_vol < 0.01, \
            f"Final volume: expected ~{expected_final_vol:.8f}, got {final_vol:.8f}"
    
        # Face count: base box has 6 faces; adding a rectangular cutout on one face
        # adds faces. A bottom-edge cutout on the bottom face creates additional planar faces.
        # Expected: 6 (base) - 1 (removed bottom portion) + 4 (cutout walls) + 1 (cutout floor) = ~10
        # But exact count depends on topology; just check > 6
        face_count = result.faces().size()
        assert face_count > 6, \
            f"Face count should be > 6 after cutout, got {face_count}"
    
        # Cutout position: the cutout interior should NOT be inside the solid
        solid_final = result.val()
        assert not solid_final.isInside(cutout_interior_pt), \
            f"Cutout interior point {cutout_interior_pt} should NOT be inside solid"
    
        # Above cutout should be inside the solid
        assert solid_final.isInside(above_cutout_pt), \
            f"Point above cutout {above_cutout_pt} should be inside solid"
    
        # Cutout is approximately 1/4 of base length
        assert abs(cut_width / base_length - 0.25) < 0.1, \
            f"Cutout width ratio: expected ~0.25, got {cut_width / base_length:.4f}"
    
        # Cutout offset from left edge
        # The leftmost X of the cutout should be at -base_length/2 + cut_offset
        expected_cut_x_start = -base_length/2 + cut_offset
        expected_cut_x_end   = expected_cut_x_start + cut_width
        # Check that a point just inside the cutout (at x = expected_cut_x_start + small delta) is NOT in solid
        test_pt_in_cut = (expected_cut_x_start + cut_width/2, 0.0, -base_height/2 + cut_height/2)
        assert not solid_final.isInside(test_pt_in_cut), \
            f"Point in cutout {test_pt_in_cut} should NOT be inside solid"
    
        print("\n[Final verification] All assertions PASSED.")
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/claude_react_cadtests_print_detailed_22/generation_20260226_181347/generated_models/00997068/gpt_generated.stl')
