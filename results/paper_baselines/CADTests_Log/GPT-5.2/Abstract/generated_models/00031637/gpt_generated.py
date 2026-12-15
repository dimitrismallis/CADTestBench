import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 120.0   # length (X) - "long"
        W = 30.0    # width  (Y)
        H = 20.0    # height (Z)
    
        cut_L = L / 4.0         # 1/4 length
        cut_W = W               # same width
        cut_H = 3.0 * H / 4.0   # 3/4 height
    
        TOL = 1e-6
    
        # --- Step 1: Create base long rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        print(f"[Step 1 - Base prism] BoundingBox (x,y,z) = ({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"[Step 1 - Base prism] Expected (L,W,H) = ({L:.3f}, {W:.3f}, {H:.3f})")
        print(f"[Step 1 - Base prism] Volume = {vol1:.3f}, expected = {L*W*H:.3f}")
        print(f"[Step 1 - Base prism] Faces count = {result.faces().size()} (expected 6)")
        ok_dims_1 = (abs(bb1.xlen - L) < 1e-3 and abs(bb1.ylen - W) < 1e-3 and abs(bb1.zlen - H) < 1e-3)
        print(f"[Step 1 - Base prism] {'PASS' if ok_dims_1 else 'MISMATCH: base dimensions incorrect'}")
    
        # --- Step 2: Create the cutout prism positioned on the right side ---
        # Base extents: x in [-L/2, +L/2], z in [-H/2, +H/2]
        # Cutout should have its right face at x=+L/2, and bottom at z=-H/2
        cut_center_x = (L / 2.0) - (cut_L / 2.0)
        cut_center_y = 0.0
        cut_center_z = (-H / 2.0) + (cut_H / 2.0)
    
        cutout = (
            cq.Workplane("XY")
            .box(cut_L, cut_W, cut_H, centered=True)
            .translate((cut_center_x, cut_center_y, cut_center_z))
        )
    
        # --- Debug: Step 2 ---
        bb2 = cutout.val().BoundingBox()
        vol2 = cutout.val().Volume()
        print(f"[Step 2 - Cutout prism] Cutout dims (x,y,z) = ({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"[Step 2 - Cutout prism] Expected dims = ({cut_L:.3f}, {cut_W:.3f}, {cut_H:.3f})")
        print(f"[Step 2 - Cutout prism] Cutout BB xmin/xmax = ({bb2.xmin:.3f}, {bb2.xmax:.3f}), expected xmax ~ {L/2.0:.3f}")
        print(f"[Step 2 - Cutout prism] Cutout BB zmin/zmax = ({bb2.zmin:.3f}, {bb2.zmax:.3f}), expected zmin ~ {-H/2.0:.3f}")
        print(f"[Step 2 - Cutout prism] Volume = {vol2:.3f}, expected = {(cut_L*cut_W*cut_H):.3f}")
        ok_dims_2 = (abs(bb2.xlen - cut_L) < 1e-3 and abs(bb2.ylen - cut_W) < 1e-3 and abs(bb2.zlen - cut_H) < 1e-3)
        ok_pos_2 = (abs(bb2.xmax - (L/2.0)) < 1e-3 and abs(bb2.zmin - (-H/2.0)) < 1e-3)
        print(f"[Step 2 - Cutout prism] {'PASS' if (ok_dims_2 and ok_pos_2) else 'MISMATCH: cutout size/position incorrect'}")
    
        # --- Step 3: Cut the prism from the base ---
        result = result.cut(cutout)
    
        # --- Debug: Step 3 ---
        bb3 = result.val().BoundingBox()
        vol3 = result.val().Volume()
        expected_vol3 = L * W * H - cut_L * cut_W * cut_H
        print(f"[Step 3 - After cut] BoundingBox (x,y,z) = ({bb3.xlen:.3f}, {bb3.ylen:.3f}, {bb3.zlen:.3f})")
        print(f"[Step 3 - After cut] Expected BB unchanged = ({L:.3f}, {W:.3f}, {H:.3f})")
        print(f"[Step 3 - After cut] Volume = {vol3:.3f}, expected = {expected_vol3:.3f}")
        print(f"[Step 3 - After cut] Faces count = {result.faces().size()} (expected > 6 due to internal faces)")
        ok_dims_3 = (abs(bb3.xlen - L) < 1e-3 and abs(bb3.ylen - W) < 1e-3 and abs(bb3.zlen - H) < 1e-3)
        ok_vol_3 = (abs(vol3 - expected_vol3) / expected_vol3 < 1e-4)
        print(f"[Step 3 - After cut] {'PASS' if (ok_dims_3 and ok_vol_3) else 'MISMATCH: final dims/volume incorrect'}")
    
        # --- Final object verification ---
        final = result
        solid = final.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < 1e-6, f"Overall length (X) expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall width (Y) expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < 1e-6, f"Overall height (Z) expected {H}, got {bb.zlen}"
    
        # Volume check
        expected_vol = L * W * H - cut_L * cut_W * cut_H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume expected {expected_vol}, got {actual_vol}"
        )
    
        # Sanity: should still be a single solid
        assert final.solids().size() == 1, f"Expected 1 solid, got {final.solids().size()}"
    
        # Cut should introduce additional planar faces beyond a simple box
        planar_faces = final.faces("%Plane").size()
        assert planar_faces >= 6, f"Expected at least 6 planar faces, got {planar_faces}"
        assert final.faces().size() > 6, f"Expected >6 total faces after cut, got {final.faces().size()}"
    
        # Check that the cut actually removed material near right side at a point inside the cutout region
        # Choose a point well inside the cut volume: near right side, centered in Y, and at low Z within cut height.
        test_pt = (L/2.0 - cut_L/2.0, 0.0, -H/2.0 + cut_H/2.0)
        assert not solid.isInside(test_pt, tolerance=1e-6), f"Point {test_pt} should be in the removed cutout (not inside solid)"
    
        # Check a point that should remain (left side center)
        keep_pt = (-L/4.0, 0.0, 0.0)
        assert solid.isInside(keep_pt, tolerance=1e-6), f"Point {keep_pt} should remain inside solid"
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00031637/gpt_generated.stl')
