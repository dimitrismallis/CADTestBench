import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} | "
            f"x=[{bb.xmin:.3f},{bb.xmax:.3f}] y=[{bb.ymin:.3f},{bb.ymax:.3f}] z=[{bb.zmin:.3f},{bb.zmax:.3f}]"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        page_w = 80.0          # width away from hinge
        page_h = 110.0         # height
        page_t = 3.0           # thickness
        open_angle = 130.0     # obtuse dihedral opening angle between pages (>90)
    
        # Hinge axis along global Y through origin
        hinge_axis_start = (0, 0, 0)
        hinge_axis_end = (0, 1, 0)
    
        # Rotate right page by theta about Y, where theta = 180 - open_angle
        theta = 180.0 - open_angle  # e.g. 50 degrees
        theta_rad = math.radians(theta)
    
        # --- Step 1: Left page (thin plate), inner edge on x=0 ---
        left = (
            cq.Workplane("XY")
            .box(page_w, page_h, page_t, centered=True)
            .translate((-page_w / 2.0, 0, 0))
        )
    
        # --- Debug: Step 1 ---
        bb1 = left.val().BoundingBox()
        vol1 = left.val().Volume()
        expected_vol1 = page_w * page_h * page_t
        print("[Step 1 - Left page] BoundingBox:", _bb_str(bb1))
        print(f"[Step 1 - Left page] Expected xmin ~ {-page_w:.3f}, xmax ~ 0.000")
        print(f"[Step 1 - Left page] Volume: {vol1:.3f}, expected: {expected_vol1:.3f}")
        print(f"[Step 1 - Left page] Faces: {left.faces().size()} (expected 6)")
        print(
            "[Step 1 - Left page]",
            "PASS" if (abs(bb1.xmin + page_w) < 1e-3 and abs(bb1.xmax - 0.0) < 1e-3 and abs(vol1 - expected_vol1) / expected_vol1 < 1e-6)
            else "MISMATCH: left page placement/volume",
        )
    
        # --- Step 2: Right page (thin plate), inner edge on x=0, rotated about hinge, then union ---
        right = (
            cq.Workplane("XY")
            .box(page_w, page_h, page_t, centered=True)
            .translate((page_w / 2.0, 0, 0))
            .rotate(hinge_axis_start, hinge_axis_end, theta)
        )
    
        result = left.union(right)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        expected_vol2 = 2.0 * expected_vol1
    
        # Expected xmax after rotation: x = page_w * cos(theta) + (page_t/2)*sin(theta) (conservative using half-thickness)
        # because points at z=±t/2 gain an x component under Y-rotation.
        expected_xmax_approx = page_w * math.cos(theta_rad) + (page_t / 2.0) * abs(math.sin(theta_rad))
    
        print("[Step 2 - Union + Rotate] theta(deg) =", theta)
        print("[Step 2 - Union + Rotate] BoundingBox:", _bb_str(bb2))
        print(f"[Step 2 - Union + Rotate] Volume: {vol2:.3f}, expected ~ {expected_vol2:.3f}")
        print(f"[Step 2 - Union + Rotate] Expected xmax approx: {expected_xmax_approx:.3f}")
        print(f"[Step 2 - Union + Rotate] Solids: {result.solids().size()} (expected 1)")
        print(f"[Step 2 - Union + Rotate] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 0)")
        print(
            "[Step 2 - Union + Rotate]",
            "PASS" if (result.solids().size() == 1 and abs(vol2 - expected_vol2) / expected_vol2 < 0.02)
            else "MISMATCH: union/volume outside loose tolerance",
        )
    
        # --- Step 3: Face-type sanity ---
        planar_faces = result.faces("%Plane").size()
        total_faces = result.faces().size()
        print(f"[Step 3 - Face report] Total faces: {total_faces}")
        print(f"[Step 3 - Face report] Planar faces: {planar_faces} (expected == total)")
        print(
            "[Step 3 - Face report]",
            "PASS" if planar_faces == total_faces else "MISMATCH: unexpected non-planar faces found",
        )
    
        # --- Final object verification ---
        TOL = 1e-2
    
        # A) One solid
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # B) Basic bounding box constraints
        assert abs(bb.xmin + page_w) < TOL, f"xmin expected ~{-page_w:.3f}, got {bb.xmin:.3f}"
        assert bb.xmax > 0, f"xmax expected > 0, got {bb.xmax:.3f}"
        # xmax should be close to projection estimate (allow generous tolerance for kernel + thickness effects)
        assert abs(bb.xmax - expected_xmax_approx) < 2.0, (
            f"xmax expected approx {expected_xmax_approx:.3f} (±2.0), got {bb.xmax:.3f}"
        )
    
        # C) Z extent must be larger than thickness because page is rotated out of XY
        assert open_angle > 90.0, f"Open angle must be obtuse (>90°). Got {open_angle}"
        assert theta > 0.0, f"Rotation theta must be > 0 for an open book. Got theta={theta}"
        assert bb.zlen > page_t + 5.0, f"Expected zlen > {page_t+5.0:.3f} due to opening, got {bb.zlen:.3f}"
    
        # D) Volume: allow looser tolerance (boolean fusion tolerances can create small slivers)
        expected_total_vol = 2.0 * page_w * page_h * page_t
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 0.02, (
            f"Volume mismatch: expected ~{expected_total_vol:.3f} (±2%), got {actual_vol:.3f}"
        )
    
        # E) Only planar faces expected
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Expected all faces planar; planar={result.faces('%Plane').size()}, total={result.faces().size()}"
        )
    
        # F) “Single hinge edge” plausibility via inside/outside probes near the hinge (soft geometric validation)
        # - Point slightly inside left page (x negative) should be inside.
        # - Point slightly inside right page (x positive, small negative z because right page rotates downward for +theta)
        #   should be inside.
        # - Point near hinge but between pages (small +x, small +z) should be outside for this rotation direction.
        eps = 0.5
        p_left = (-eps, 0, 0)
        p_right = (eps, 0, -eps)
        p_between = (eps, 0, eps)
    
        assert solid.isInside(p_left, tolerance=1e-6), f"Expected point {p_left} inside (left page), but it was outside"
        assert solid.isInside(p_right, tolerance=1e-6), f"Expected point {p_right} inside (right page), but it was outside"
        assert not solid.isInside(p_between, tolerance=1e-6), (
            f"Expected point {p_between} outside (between pages), but it was inside"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00681053/gpt_generated.stl')
