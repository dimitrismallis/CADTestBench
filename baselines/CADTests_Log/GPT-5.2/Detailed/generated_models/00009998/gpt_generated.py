import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        L = 0.333333   # rectangle length (X)
        W = 0.066667   # rectangle width  (Y)
        H_rect = 0.083333  # rectangle height (Z)
    
        R_cyl = 0.022222   # cylinder radius
        H_cyl = 0.666667   # cylinder height
    
        # Place cylinder "on one side" very close to the long edge:
        # Keep its center at y = +W/2 - small_clearance, so it's close to the +Y edge but still on the top face.
        clearance = 0.001  # small offset from the edge
        cyl_center_y = (W / 2.0) - clearance
        cyl_center_x = 0.0
    
        # --- Step 1: Base rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H_rect, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H_rect
        print("[Step 1 - Base box] BoundingBox (xlen,ylen,zlen): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | expected: {L:.6f}, {W:.6f}, {H_rect:.6f}")
        print(f"[Step 1 - Base box] Volume: {s1.Volume():.9f} | expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Base box] Faces: {result.faces().size()} | expected: 6")
        print("[Step 1 - Base box] " +
              ("PASS" if (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - H_rect) < 1e-6) else "MISMATCH: box dims"))
    
        # --- Step 2: Add cylinder protruding upward from top face, near +Y edge ---
        # Create cylinder centered at its own mid-height, then translate so its bottom sits on top face of box.
        cyl = (
            cq.Workplane("XY")
            .cylinder(H_cyl, R_cyl, centered=True)
            .translate((cyl_center_x, cyl_center_y, (H_rect / 2.0) + (H_cyl / 2.0)))
        )
        result = result.union(cyl)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        vol2 = s2.Volume()
        expected_cyl_vol = math.pi * (R_cyl ** 2) * H_cyl
        expected_vol2 = expected_vol1 + expected_cyl_vol
        expected_zlen2 = H_rect + H_cyl
        expected_ylen2 = max(W, 2 * (abs(cyl_center_y) + R_cyl))  # approximate overall Y span with cylinder
        print("[Step 2 - Union cylinder] BoundingBox (xlen,ylen,zlen): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} | expected zlen ~ {expected_zlen2:.6f}")
        print(f"[Step 2 - Union cylinder] Volume: {vol2:.9f} | expected ~ {expected_vol2:.9f}")
        print(f"[Step 2 - Union cylinder] Total faces: {result.faces().size()} (info)")
        print(f"[Step 2 - Union cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} | expected: 1")
        print("[Step 2 - Union cylinder] " +
              ("PASS" if (abs(bb2.zlen - expected_zlen2) < 1e-6 and result.faces('%Cylinder').size() == 1) else "MISMATCH: height/cylinder face count"))
    
        # --- Final object verification ---
        TOL = 5e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < 1e-3, f"Overall X length: expected ~{L}, got {bb.xlen}"
        # Y length should be at least W, likely larger due to cylinder near edge
        assert bb.ylen > W - TOL, f"Overall Y length: expected >= {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H_rect + H_cyl)) < 1e-6, f"Overall Z length: expected {H_rect + H_cyl}, got {bb.zlen}"
    
        # Cylinder existence checks
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (outer cylinder), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check (union should not overlap except at contact face, so volumes should add)
        expected_total_vol = expected_vol1 + expected_cyl_vol
        actual_total_vol = solid.Volume()
        rel_err = abs(actual_total_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 1e-3, f"Volume: expected ~{expected_total_vol}, got {actual_total_vol} (rel err {rel_err})"
    
        # Check cylinder sits on top face of rectangle: point just above top face at cylinder center should be inside
        # (and point just below top face at cylinder center but outside box height should still be inside box region).
        z_top_box = H_rect / 2.0
        p_inside_cyl = (cyl_center_x, cyl_center_y, z_top_box + 0.01)
        assert solid.isInside(p_inside_cyl, tolerance=1e-6), (
            f"Cylinder placement: expected point {p_inside_cyl} inside solid (cylinder above top face), but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009998/gpt_generated.stl')
