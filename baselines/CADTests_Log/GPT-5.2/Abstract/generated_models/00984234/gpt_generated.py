import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 60.0
        H = 40.0
        t = 3.0
    
        notch_w = 8.0
        notch_h = 6.0
    
        eps = 0.5  # small thickness for intermediate "sketch" inspection as a thin solid
    
        def debug_solid(label, wp, expected_dims=None, expected_vol=None):
            s = wp.val()
            bb = s.BoundingBox()
            vol = s.Volume()
            face_count = wp.faces().size()
            cyl_faces = wp.faces("%Cylinder").size()
    
            print(f"[{label}] BB (x,y,z)=({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
            print(f"[{label}] Volume={vol:.3f}, Faces={face_count}, CylFaces={cyl_faces}")
    
            ok = True
            if expected_dims is not None:
                ex, ey, ez = expected_dims
                print(f"[{label}] Expected BB=({ex:.3f}, {ey:.3f}, {ez:.3f})")
                ok = ok and (abs(bb.xlen - ex) < 1e-3) and (abs(bb.ylen - ey) < 1e-3) and (abs(bb.zlen - ez) < 1e-3)
            if expected_vol is not None:
                print(f"[{label}] Expected Vol≈{expected_vol:.3f}")
                ok = ok and (abs(vol - expected_vol) / max(1.0, abs(expected_vol)) < 1e-3)
    
            print(f"[{label}] {'PASS' if ok else 'MISMATCH'}")
    
        # Corner notch centers (outer rect is centered)
        bl_center = (-W/2 + notch_w/2, -H/2 + notch_h/2)
        br_center = ( W/2 - notch_w/2, -H/2 + notch_h/2)
    
        # --- Step 1: Outer rectangle "sketch" (inspected via thin extrusion) ---
        step1 = cq.Workplane("XY").rect(W, H).extrude(eps)
    
        # --- Debug: Step 1 ---
        expected_vol1 = W * H * eps
        debug_solid("Step 1 - Outer rectangle (thin solid)", step1, expected_dims=(W, H, eps), expected_vol=expected_vol1)
        print(f"[Step 1 - Outer rectangle] Planar faces: {step1.faces('%Plane').size()} (expected: 6)")
        print(f"[Step 1 - Outer rectangle] {'PASS' if step1.faces('%Plane').size() == 6 else 'MISMATCH'}")
    
        # --- Step 2: Apply two rectangular cutouts at bottom corners (still thin solid) ---
        expected_area2 = (W * H) - 2.0 * (notch_w * notch_h)
        expected_vol2 = expected_area2 * eps
    
        step2 = (
            step1
            .faces(">Z").workplane()
            .pushPoints([bl_center, br_center])
            .rect(notch_w, notch_h)
            .cutBlind(-eps)
        )
    
        # --- Debug: Step 2 ---
        debug_solid("Step 2 - Corner cutouts (thin solid)", step2, expected_dims=(W, H, eps), expected_vol=expected_vol2)
        print(f"[Step 2 - Corner cutouts] Cylindrical faces: {step2.faces('%Cylinder').size()} (expected: 0)")
        print(f"[Step 2 - Corner cutouts] {'PASS' if step2.faces('%Cylinder').size() == 0 else 'MISMATCH'}")
    
        # --- Step 3: Final extrusion thickness t with the same cutouts ---
        result = (
            cq.Workplane("XY")
            .rect(W, H)
            .extrude(t)
            .faces(">Z").workplane()
            .pushPoints([bl_center, br_center])
            .rect(notch_w, notch_h)
            .cutBlind(-t)
        )
    
        # --- Debug: Step 3 ---
        expected_vol3 = expected_area2 * t
        debug_solid("Step 3 - Final solid", result, expected_dims=(W, H, t), expected_vol=expected_vol3)
        print(f"[Step 3 - Final solid] Planar faces: {result.faces('%Plane').size()} (expected: >6 due to notches)")
        print(f"[Step 3 - Final solid] {'PASS' if result.faces('%Cylinder').size() == 0 else 'MISMATCH'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - W) < TOL, f"Overall X: expected {W}, got {bb.xlen}"
        assert abs(bb.ylen - H) < TOL, f"Overall Y: expected {H}, got {bb.ylen}"
        assert abs(bb.zlen - t) < TOL, f"Overall Z: expected {t}, got {bb.zlen}"
    
        expected_vol = expected_area2 * t
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Notch checks: points in removed regions should be outside
        z_test = t / 2.0
        p_bl = (-(W/2) + notch_w*0.5, -(H/2) + notch_h*0.5, z_test)
        p_br = ((W/2) - notch_w*0.5, -(H/2) + notch_h*0.5, z_test)
        assert not solid.isInside(p_bl, tolerance=1e-6), f"BL notch missing: point {p_bl} is inside"
        assert not solid.isInside(p_br, tolerance=1e-6), f"BR notch missing: point {p_br} is inside"
    
        # A central point should remain inside
        assert solid.isInside((0, 0, z_test), tolerance=1e-6), "Center point expected inside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00984234/gpt_generated.stl')
