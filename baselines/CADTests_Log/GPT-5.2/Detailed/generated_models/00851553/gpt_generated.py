import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (from prompt) ---
        L_top = 1.05974
        W_top = 0.362338
        H_top = W_top
    
        L_cut = 0.954546
        W_cut = 0.261039
        D_cut = 0.314632
    
        L_leg = 0.041039
        W_leg = 0.136796
        H_leg = 0.314632
    
        D_rod = 0.108522
        R_rod = D_rod / 2.0
    
        # Derived placements
        x_leg_center_offset = (L_top / 2.0) - (L_leg / 2.0)
        rod_len = (L_top - 2.0 * L_leg)
    
        z_leg_bottom = -H_top / 2.0 - H_leg
        rod_z = z_leg_bottom + 0.25 * H_leg  # near bottom end
    
        # --- Step 1: Upper part (bench top) ---
        result = cq.Workplane("XY").box(L_top, W_top, H_top, centered=True)
    
        # --- Debug: Step 1 ---
        bb = result.val().BoundingBox()
        print("[Step 1 - Top] BoundingBox (x,y,z): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected: {L_top}, {W_top}, {H_top}")
        print(f"[Step 1 - Top] Volume: {result.val().Volume():.9f} | expected: {L_top*W_top*H_top:.9f}")
        print(f"[Step 1 - Top] Faces: {result.faces().size()} | expected: 6")
        print(f"[Step 1 - Top] "
              f"{'PASS' if abs(bb.xlen-L_top)<1e-6 and abs(bb.ylen-W_top)<1e-6 and abs(bb.zlen-H_top)<1e-6 else 'MISMATCH: top dims'}")
    
        # --- Step 2: Pocket cut (hollow inside) ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .rect(L_cut, W_cut)
            .cutBlind(-D_cut)
        )
    
        # --- Debug: Step 2 ---
        bb = result.val().BoundingBox()
        expected_vol_step2 = L_top * W_top * H_top - (L_cut * W_cut * D_cut)
        print("[Step 2 - Pocket] BoundingBox (x,y,z): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected unchanged outer: {L_top}, {W_top}, {H_top}")
        print(f"[Step 2 - Pocket] Volume: {result.val().Volume():.9f} | expected: {expected_vol_step2:.9f}")
        print(f"[Step 2 - Pocket] Faces: {result.faces().size()} | (should be > 6 due to interior faces)")
        print(f"[Step 2 - Pocket] Cylindrical faces: {result.faces('%Cylinder').size()} | expected: 0")
        print(f"[Step 2 - Pocket] "
              f"{'PASS' if abs(result.val().Volume()-expected_vol_step2)/expected_vol_step2 < 1e-3 else 'MISMATCH: pocket volume'}")
    
        # --- Step 3: Add legs ---
        z_leg_center = -H_top/2.0 - H_leg/2.0
        left_leg = cq.Workplane("XY").box(L_leg, W_leg, H_leg, centered=True).translate((-x_leg_center_offset, 0, z_leg_center))
        right_leg = cq.Workplane("XY").box(L_leg, W_leg, H_leg, centered=True).translate((x_leg_center_offset, 0, z_leg_center))
        result = result.union(left_leg).union(right_leg)
    
        # --- Debug: Step 3 ---
        bb = result.val().BoundingBox()
        expected_z = H_top + H_leg
        expected_vol_step3 = expected_vol_step2 + 2.0 * (L_leg * W_leg * H_leg)
        print("[Step 3 - Legs] BoundingBox (x,y,z): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected z ~= {expected_z}")
        print(f"[Step 3 - Legs] Volume: {result.val().Volume():.9f} | expected approx: {expected_vol_step3:.9f}")
        print(f"[Step 3 - Legs] Faces: {result.faces().size()} | (increases from Step 2)")
        print(f"[Step 3 - Legs] "
              f"{'PASS' if abs(bb.zlen-expected_z)<1e-6 else 'MISMATCH: overall height after legs'}")
    
        # --- Step 4: Rod connecting legs ---
        # Build rod explicitly along global X axis so Y extent is only the diameter.
        rod = (
            cq.Workplane("XY")
            .cylinder(rod_len, R_rod, direct=(1, 0, 0))
            .translate((0, 0, rod_z))
        )
        result = result.union(rod)
    
        # --- Debug: Step 4 ---
        bb = result.val().BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        print("[Step 4 - Rod] BoundingBox (x,y,z): "
              f"{bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f} | expected y ~= {W_top} (top dominates)")
        print(f"[Step 4 - Rod] Cylindrical faces: {cyl_faces} | expected: >= 1")
        print(f"[Step 4 - Rod] Volume: {result.val().Volume():.9f}")
        print(f"[Step 4 - Rod] "
              f"{'PASS' if (cyl_faces >= 1 and bb.ylen <= W_top + 1e-6) else 'MISMATCH: rod orientation/overall Y'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert abs(bb.xlen - L_top) < 1e-5, f"Overall X length expected {L_top}, got {bb.xlen}"
        assert abs(bb.ylen - W_top) < 1e-5, f"Overall Y width expected {W_top}, got {bb.ylen}"
        assert abs(bb.zlen - (H_top + H_leg)) < 1e-5, f"Overall Z height expected {H_top + H_leg}, got {bb.zlen}"
    
        rod_vol = math.pi * (R_rod ** 2) * rod_len
        expected_total = expected_vol_step3 + rod_vol
    
        rel_err = abs(vol - expected_total) / expected_total
        assert rel_err < 0.02, f"Total volume expected ~{expected_total}, got {vol} (rel err {rel_err:.4f})"
    
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces >= 1, f"Expected >=1 cylindrical face from rod, got {cyl_faces}"
    
        solid_count = result.solids().size()
        assert solid_count == 1, f"Expected 1 solid, got {solid_count}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00851553/gpt_generated.stl')
