import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 1.05964
        W = 0.56859
        H = 0.26362
    
        cut_L = L / 4.0                 # spec says approx 0.206758, but true quarter is 0.26491
        cut_W = W                       # same width as original
        cut_H = 3.0 * H / 4.0           # approx 0.197715 (spec approx 0.186082, but 3/4 of H is this)
    
        # --- Step 1: Base long rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base prism]")
        print(f"  BoundingBox (x,y,z) = ({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) expected=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume = {vol1:.9f} expected={exp_vol1:.9f}")
        print(f"  Faces = {result.faces().size()} expected=6")
        print(f"  PASS? {abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6}")
    
        # --- Step 2: Create and position cut-out prism (right side) ---
        # Place cut prism so its right face aligns with base right face (x = +L/2),
        # and so it starts at the bottom (z from -H/2 up to -H/2 + cut_H).
        cut_center_x = (L/2.0) - (cut_L/2.0)
        cut_center_z = (-H/2.0) + (cut_H/2.0)
    
        cutter = (
            cq.Workplane("XY")
            .box(cut_L, cut_W, cut_H, centered=True)
            .translate((cut_center_x, 0.0, cut_center_z))
        )
    
        # --- Debug: Step 2 ---
        bb2 = cutter.val().BoundingBox()
        vol2 = cutter.val().Volume()
        exp_vol2 = cut_L * cut_W * cut_H
        print("[Step 2 - Cutter prism]")
        print(f"  Cutter center expected at x={cut_center_x:.6f}, z={cut_center_z:.6f}")
        print(f"  BoundingBox (x,y,z) = ({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) expected=({cut_L:.6f}, {cut_W:.6f}, {cut_H:.6f})")
        print(f"  BoundingBox x-range = ({bb2.xmin:.6f}, {bb2.xmax:.6f}) expected approx=({L/2-cut_L:.6f}, {L/2:.6f})")
        print(f"  BoundingBox z-range = ({bb2.zmin:.6f}, {bb2.zmax:.6f}) expected approx=({-H/2:.6f}, {-H/2+cut_H:.6f})")
        print(f"  Volume = {vol2:.9f} expected={exp_vol2:.9f}")
        print(f"  Faces = {cutter.faces().size()} expected=6")
        ok_dims = abs(bb2.xlen-cut_L)<1e-6 and abs(bb2.ylen-cut_W)<1e-6 and abs(bb2.zlen-cut_H)<1e-6
        ok_pos = abs(bb2.xmax - (L/2.0)) < 1e-6 and abs(bb2.zmin - (-H/2.0)) < 1e-6
        print(f"  PASS? {ok_dims and ok_pos}")
    
        # --- Step 3: Cut the prism from the base ---
        result = result.cut(cutter)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        exp_vol3 = exp_vol1 - exp_vol2
        print("[Step 3 - After cut]")
        print(f"  BoundingBox (x,y,z) = ({bb3.xlen:.6f}, {bb3.ylen:.6f}, {bb3.zlen:.6f}) expected overall unchanged=({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"  Volume = {vol3:.9f} expected={exp_vol3:.9f}")
        print(f"  Faces total = {result.faces().size()} (should be > 6 due to cutout)")
        print(f"  Planar faces = {result.faces('%Plane').size()} (informational)")
        print(f"  PASS? {abs(bb3.xlen-L)<1e-6 and abs(bb3.ylen-W)<1e-6 and abs(bb3.zlen-H)<1e-6}")
    
        # --- Final object verification ---
        TOL = 1e-6
        bb = result.val().BoundingBox()
    
        # Overall extents unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall length (X): expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width (Y): expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall height (Z): expected {H}, got {bb.zlen}"
    
        # Volume matches base minus cut (within tight tolerance since it's all exact boxes)
        base_vol = L * W * H
        cut_vol = cut_L * cut_W * cut_H
        expected_vol = base_vol - cut_vol
        got_vol = result.val().Volume()
        assert abs(got_vol - expected_vol) < 1e-7, f"Volume: expected {expected_vol}, got {got_vol}"
    
        # Ensure still one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Ensure the cut created additional faces beyond a simple box
        face_count = result.faces().size()
        assert face_count > 6, f"Faces: expected >6 after cutout, got {face_count}"
    
        # Sanity check: there should be a point in the intended removed region that is NOT inside final shape
        # Choose a point clearly within the removed block (near right side, centered in Y, near bottom)
        test_point_removed = (L/2.0 - cut_L/2.0, 0.0, -H/2.0 + cut_H/2.0)
        assert not result.val().isInside(test_point_removed, tolerance=1e-9), (
            f"Cutout containment: point {test_point_removed} should be outside (removed), but is inside"
        )
    
        # And a point on the left side should still be inside
        test_point_kept = (-L/2.0 + 0.01, 0.0, 0.0)
        assert result.val().isInside(test_point_kept, tolerance=1e-9), (
            f"Kept region containment: point {test_point_kept} should be inside, but is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00031637/gpt_generated.stl')
