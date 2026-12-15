import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f}, "
                f"xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
                f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
                f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f}")
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L1, W1, H = 0.75, 0.75, 0.00195
        L2, W2 = 0.281257, 0.0625
    
        # --- Step 1: Main rectangle (thin plate) ---
        main = cq.Workplane("XY").box(L1, W1, H, centered=True)
    
        # --- Debug: Step 1 ---
        main_s = main.val()
        bb = main_s.BoundingBox()
        print("[Step 1 - Main plate] BoundingBox:", _bb_info(main_s))
        print(f"[Step 1 - Main plate] Expected lens: x={L1}, y={W1}, z={H}")
        print(f"[Step 1 - Main plate] Volume: {main_s.Volume():.9f} (expected: {L1*W1*H:.9f})")
        print(f"[Step 1 - Main plate] Faces: {main.faces().size()} (expected: 6)")
        print("[Step 1 - Main plate] "
              + ("PASS" if (abs(bb.xlen-L1) < 1e-6 and abs(bb.ylen-W1) < 1e-6 and abs(bb.zlen-H) < 1e-6) else "MISMATCH: dimensions wrong"))
    
        # --- Step 2: Smaller rectangle, connected to right edge, starting halfway up ---
        # Placement logic:
        # - Main spans x in [-L1/2, +L1/2], y in [-W1/2, +W1/2]
        # - Small plate should have its LEFT face at x=+L1/2, so its center x is +L1/2 + L2/2
        # - "Starting halfway up its height" interpreted as: small plate's bottom edge at y=0 (mid-height of main in Y).
        #   So small plate center y is 0 + W2/2.
        x2c = (L1 / 2.0) + (L2 / 2.0)
        y2c = (W2 / 2.0)
        small = cq.Workplane("XY").box(L2, W2, H, centered=True).translate((x2c, y2c, 0))
    
        # Union with main
        result = main.union(small)
    
        # --- Debug: Step 2 ---
        res_s = result.val()
        bb2 = res_s.BoundingBox()
        expected_xlen = L1 + L2
        expected_ymin = -W1 / 2.0
        expected_ymax = W1 / 2.0
        expected_ylen = expected_ymax - expected_ymin  # still W1, since small stays within [-0.375, +0.375]
        expected_zlen = H
    
        expected_vol = (L1 * W1 * H) + (L2 * W2 * H)
    
        print("[Step 2 - Add small plate + union] BoundingBox:", _bb_info(res_s))
        print(f"[Step 2 - Add small plate + union] Expected lens: x={expected_xlen}, y={expected_ylen}, z={expected_zlen}")
        print(f"[Step 2 - Add small plate + union] Volume: {res_s.Volume():.9f} (expected: {expected_vol:.9f})")
        print(f"[Step 2 - Add small plate + union] Faces: {result.faces().size()} (informational; may vary with coplanar merge)")
        print("[Step 2 - Add small plate + union] "
              + ("PASS" if (abs(bb2.xlen-expected_xlen) < 1e-6 and abs(bb2.ylen-expected_ylen) < 1e-6 and abs(bb2.zlen-expected_zlen) < 1e-6) else "MISMATCH: overall dims wrong"))
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - (L1 + L2)) < TOL, f"X length: expected {L1+L2}, got {bb.xlen}"
        assert abs(bb.ylen - W1) < TOL, f"Y length: expected {W1}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z (thickness): expected {H}, got {bb.zlen}"
    
        # Check critical placement: small plate attaches to right edge, and starts at y=0
        # Right face of union should be at x = L1/2 + L2
        expected_xmax = (L1 / 2.0) + L2
        assert abs(bb.xmax - expected_xmax) < TOL, f"xmax: expected {expected_xmax}, got {bb.xmax}"
        # Left face should remain at x=-L1/2
        expected_xmin = -L1 / 2.0
        assert abs(bb.xmin - expected_xmin) < TOL, f"xmin: expected {expected_xmin}, got {bb.xmin}"
    
        # Verify volume (no overlap expected; union should sum volumes)
        vol = result.val().Volume()
        assert abs(vol - expected_vol) < max(1e-12, expected_vol * 1e-6), f"Volume: expected {expected_vol}, got {vol}"
    
        # Verify the small plate's bottom edge is at y=0 by checking that point just inside small at y=eps is inside,
        # and point just below at y=-eps at same x is inside main (it is), but we can at least ensure small doesn't extend below y=0.
        # So: overall ymax/ymin remain main's, and small's ymin should be 0; we can check union does not extend below main anyway.
        # We'll additionally check that the union contains a point in the small plate region at y=W2/4 and does NOT contain a point
        # in small-plate x-range at y=-W2/4 outside main? Actually that would still be inside main for y=-W2/4. So instead:
        # check a point just below y=0 but beyond main in x (where only small could exist) is NOT inside.
        # Choose x in the small extension region: x = L1/2 + L2/2, y = -1e-4 (negative), z=0.
        test_x = (L1 / 2.0) + (L2 / 2.0)
        assert result.val().isInside((test_x, 0.001, 0.0), tolerance=1e-9), "Expected a point inside the small plate to be inside the solid"
        assert not result.val().isInside((test_x, -0.001, 0.0), tolerance=1e-9), (
            "Expected a point below y=0 in the small-plate extension x-range to be outside (small should start at y=0)"
        )
    
        # Sanity: should be a single solid
        assert result.solids().size() == 1, f"Expected 1 solid after union, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00000960/gpt_generated.stl')
