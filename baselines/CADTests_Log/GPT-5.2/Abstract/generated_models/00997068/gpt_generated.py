import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 200.0   # very long length (X)
        W = 40.0    # width (Y)
        T = 8.0     # slight extrusion thickness (Z)
    
        # Cutout: about 1/4 length of original, near bottom-right (+X, -Y)
        cut_L = L / 4.0          # along X
        cut_W = W * 0.45         # along Y (small-ish relative to bar width)
        cut_depth = T            # cut through the full thickness
    
        # Place cutout so it's toward bottom-right, leaving a small margin
        margin_x = 10.0
        margin_y = 6.0
        cut_cx = (L / 2.0) - margin_x - (cut_L / 2.0)   # center x near +X side
        cut_cy = (-W / 2.0) + margin_y + (cut_W / 2.0)  # center y near -Y side
    
        # --- Step 1: Sketch long rectangle and slightly extrude it ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        vol1 = solid1.Volume()
        expected_vol1 = L * W * T
        print("[Step 1 - Base extrude] BoundingBox (x,y,z): "
              f"{bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f} (expected {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base extrude] Volume: {vol1:.2f} (expected {expected_vol1:.2f})")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} (expected 6 for a box)")
        print("[Step 1 - Base extrude] " +
              ("PASS" if (abs(bb1.xlen - L) < 1e-3 and abs(bb1.ylen - W) < 1e-3 and abs(bb1.zlen - T) < 1e-3) else
               "MISMATCH: base dimensions off"))
    
        # --- Step 2: Rectangular cutout towards bottom-right, ~1/4 length ---
        # Create cut sketch on top face and cut through full thickness
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(cut_cx, cut_cy)
            .rect(cut_L, cut_W)
            .cutBlind(-cut_depth)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        vol2 = solid2.Volume()
        expected_cut_vol = cut_L * cut_W * cut_depth
        expected_vol2 = expected_vol1 - expected_cut_vol
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
    
        print("[Step 2 - Cutout] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected unchanged {L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Cutout] Volume: {vol2:.2f} (expected {expected_vol2:.2f} = base - cutout)")
        print(f"[Step 2 - Cutout] Faces total: {result.faces().size()} (expected > 6 due to pocket)")
        print(f"[Step 2 - Cutout] Planar faces: {plane_faces} (expected all planar, no cylinders)")
        print(f"[Step 2 - Cutout] Cylindrical faces: {cyl_faces} (expected 0)")
        print("[Step 2 - Cutout] " +
              ("PASS" if (abs(bb2.xlen - L) < 1e-3 and abs(bb2.ylen - W) < 1e-3 and abs(bb2.zlen - T) < 1e-3) else
               "MISMATCH: cut changed outer dimensions unexpectedly"))
    
        # --- Final object verification ---
        TOL = 1e-3
        VOL_TOL_FRAC = 0.02  # allow small OCCT tolerance differences
    
        final_solid = result.val()
        bb = final_solid.BoundingBox()
        vol = final_solid.Volume()
    
        # Overall dimensions unchanged
        assert abs(bb.xlen - L) < TOL, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall thickness Z: expected {T}, got {bb.zlen}"
    
        # Sanity: still one solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume matches base minus cutout (rectangular prism cut)
        expected_vol = expected_vol2
        frac_err = abs(vol - expected_vol) / expected_vol if expected_vol != 0 else 0.0
        assert frac_err < VOL_TOL_FRAC, f"Volume: expected ~{expected_vol:.2f}, got {vol:.2f} (frac err {frac_err:.3f})"
    
        # Cutout should increase face count beyond a simple box
        assert result.faces().size() > 6, f"Faces: expected > 6 after cutout, got {result.faces().size()}"
    
        # No cylindrical faces expected from purely rectangular operations
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Verify cutout length is about 1/4 of original (parameter-level check)
        assert abs(cut_L - L/4.0) < 1e-9, f"Cutout length parameter: expected {L/4.0}, got {cut_L}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997068/gpt_generated.stl')
