import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_info(shape: cq.Shape) -> str:
        bb = shape.BoundingBox()
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} | "
            f"x=[{bb.xmin:.6f},{bb.xmax:.6f}] y=[{bb.ymin:.6f},{bb.ymax:.6f}] z=[{bb.zmin:.6f},{bb.zmax:.6f}]"
        )
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (units as-given) ---
        L = 1.23418
        W = 0.617188
        H = 0.75
    
        cyl_h = 0.140625
        cyl_d = 0.380469
        cyl_r = cyl_d / 2.0
    
        pad = 0.118359  # padding from the length edges to the cylinder outer edge
    
        # Derived placement:
        # Want each cylinder's outer edge to be 'pad' from the prism ends along X.
        # Prism extends from -L/2 to +L/2.
        # For right cylinder: (center_x + r) = (L/2 - pad) -> center_x = L/2 - pad - r
        cx = (L / 2.0) - pad - cyl_r
        x_positions = (-cx, cx)
    
        # Cylinder centers: choose y=0 (connected at centerline) and place them below prism:
        # Prism bottom at z = -H/2. Make cylinder top coincide with prism bottom -> cylinder center z:
        cz = (-H / 2.0) - (cyl_h / 2.0)
    
        # --- Step 1: Main rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = L * W * H
        print("[Step 1 - Prism] BB:", _bb_info(s1))
        print(f"[Step 1 - Prism] Expected dims: L={L}, W={W}, H={H}")
        print(f"[Step 1 - Prism] Volume={s1.Volume():.9f}, Expected={expected_vol1:.9f}")
        print(f"[Step 1 - Prism] Faces={result.faces().size()} (expected 6)")
        print(
            "[Step 1 - Prism] "
            + (
                "PASS"
                if (abs(bb1.xlen - L) < 1e-6 and abs(bb1.ylen - W) < 1e-6 and abs(bb1.zlen - H) < 1e-6)
                else "MISMATCH: prism dimensions"
            )
        )
    
        # --- Step 2: Create and union two bottom cylinders ---
        cyls = cq.Workplane("XY")
        for x in x_positions:
            cyls = cyls.union(
                cq.Workplane("XY", origin=(x, 0, cz)).cylinder(cyl_h, cyl_r, centered=True)
            )
    
        # Union cylinders with the prism
        result = result.union(cyls)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_zmin = (-H / 2.0) - cyl_h  # cylinder bottoms extend below prism bottom by cyl_h
        expected_vol2 = expected_vol1 + 2.0 * (math.pi * cyl_r * cyl_r * cyl_h)
        print("[Step 2 - Add 2 cylinders] Cylinder center X positions:", x_positions)
        print(f"[Step 2 - Add 2 cylinders] Expected |cx|={cx:.9f}, cz={cz:.9f}")
        print(
            f"[Step 2 - Add 2 cylinders] Check pad: end inset should be pad={pad}. "
            f"Computed inset={(L/2.0 - (abs(cx) + cyl_r)):.9f}"
        )
        print("[Step 2 - Add 2 cylinders] BB:", _bb_info(s2))
        print(f"[Step 2 - Add 2 cylinders] Expected zmin={expected_zmin:.9f}, actual zmin={bb2.zmin:.9f}")
        print(f"[Step 2 - Add 2 cylinders] Volume={s2.Volume():.9f}, Expected≈{expected_vol2:.9f}")
        print(f"[Step 2 - Add 2 cylinders] Total faces={result.faces().size()}")
        print(
            f"[Step 2 - Add 2 cylinders] Cylindrical faces count={result.faces('%Cylinder').size()} (expected 2)"
        )
        print(
            "[Step 2 - Add 2 cylinders] "
            + (
                "PASS"
                if (
                    abs(bb2.xlen - L) < 1e-6
                    and abs(bb2.ylen - W) < 1e-6
                    and abs(bb2.zmax - (H / 2.0)) < 1e-6
                    and abs(bb2.zmin - expected_zmin) < 1e-6
                )
                else "MISMATCH: overall bounding box after adding cylinders"
            )
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box: X and Y unchanged; Z extends downward by cyl_h.
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zmax - (H / 2.0)) < TOL, f"Overall zmax: expected {H/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"Overall zmin: expected {expected_zmin}, got {bb.zmin}"
        assert abs(bb.zlen - (H + cyl_h)) < TOL, f"Overall Z length: expected {H + cyl_h}, got {bb.zlen}"
    
        # Volume: prism + two cylinders (they just touch the prism, no overlap volume)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol2) / expected_vol2 < 1e-6, (
            f"Volume: expected {expected_vol2}, got {actual_vol}"
        )
    
        # Expect two cylindrical side faces (one per cylinder). (Note: merged cylinders would change this, but they are separate.)
        cyl_face_count = result.faces("%Cylinder").size()
        assert cyl_face_count == 2, f"Cylindrical faces: expected 2 (two cylinders), got {cyl_face_count}"
    
        # Symmetry: center of mass should lie on Y=0 and X=0 plane (symmetrical in X and Y).
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-9, f"Center of mass X: expected ~0 due to symmetry, got {com.x}"
        assert abs(com.y) < 1e-9, f"Center of mass Y: expected ~0 due to symmetry, got {com.y}"
    
        # Placement/padding along X: verify computed inset equals pad.
        inset = (L / 2.0) - (abs(cx) + cyl_r)
        assert abs(inset - pad) < 1e-9, f"Padding/inset: expected {pad}, got {inset}"
    
        # Sanity: single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520321/gpt_generated.stl')
