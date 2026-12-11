import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
            f"(xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        d_base = 1.5
        r_base = d_base / 2.0
        h_base = 0.06
    
        d_boss = 0.75
        r_boss = d_boss / 2.0
        h_boss = 0.375
    
        rect_len_x = 0.21
        rect_wid_y = 0.45
        pad_from_edge = 0.12
    
        # Derived placement for rectangle cut:
        # Place rectangle so its RIGHTMOST edge is pad_from_edge away from the base cylinder outer edge.
        # Outer edge at x = +r_base
        rect_xmax = r_base - pad_from_edge
        rect_center_x = rect_xmax - rect_len_x / 2.0
        rect_center_y = 0.0
    
        # --- Step 1: Base cylinder (Ø1.5, height 0.06) ---
        result = cq.Workplane("XY").circle(r_base).extrude(h_base)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (r_base**2) * h_base
        print("[Step 1 - Base cylinder] BB:", _bb_str(bb1))
        print(f"[Step 1 - Base cylinder] Expected BB: xlen≈{d_base}, ylen≈{d_base}, zlen≈{h_base}")
        print(f"[Step 1 - Base cylinder] Volume: {s1.Volume():.9f}, expected: {expected_vol1:.9f}")
        print(f"[Step 1 - Base cylinder] Faces: {result.faces().size()} (expected: 3)")
        print(
            "[Step 1 - Base cylinder]",
            "PASS" if (abs(bb1.xlen - d_base) < 1e-6 and abs(bb1.zlen - h_base) < 1e-6) else "MISMATCH",
        )
    
        # --- Step 2: Add concentric boss cylinder on top (Ø0.75, height 0.375) ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").circle(r_boss).extrude(h_boss)
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 + math.pi * (r_boss**2) * h_boss
        print("[Step 2 - Add boss] BB:", _bb_str(bb2))
        print(f"[Step 2 - Add boss] Expected zlen≈{h_base + h_boss}")
        print(f"[Step 2 - Add boss] Volume: {s2.Volume():.9f}, expected (no cut yet): {expected_vol2:.9f}")
        print(f"[Step 2 - Add boss] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 2)")
        print(
            "[Step 2 - Add boss]",
            "PASS" if (abs(bb2.zlen - (h_base + h_boss)) < 1e-6 and result.faces("%Cylinder").size() == 2) else "MISMATCH",
        )
    
        # --- Step 3: Cut rectangle from base only (length 0.21, width 0.45), on right side ---
        # Cut downward from the top face of the base by h_base, so the boss remains intact.
        result = (
            result
            .faces(">Z[-2]")  # the base's top face (lower of the two top-level planar faces by Z)
            .workplane(centerOption="CenterOfMass")
            .center(rect_center_x, rect_center_y)
            .rect(rect_len_x, rect_wid_y)
            .cutBlind(-h_base)
        )
    
        # --- Debug: Step 3 ---
        s3 = result.val()
        bb3 = s3.BoundingBox()
        # expected cut volume is rectangle area * base height, but only the portion that overlaps the base cylinder matters.
        # Here we designed it to be fully inside the base (by padding), so we approximate full rectangular prism removal.
        expected_cut_vol = rect_len_x * rect_wid_y * h_base
        expected_vol3_approx = expected_vol2 - expected_cut_vol
        print("[Step 3 - Rectangular cut] BB:", _bb_str(bb3))
        print(f"[Step 3 - Rectangular cut] Rectangle center x={rect_center_x:.6f}, expected xmax={rect_xmax:.6f}")
        print(f"[Step 3 - Rectangular cut] Volume: {s3.Volume():.9f}, approx expected: {expected_vol3_approx:.9f}")
        print(f"[Step 3 - Rectangular cut] Planar faces: {result.faces('%Plane').size()} (>= expected due to cut)")
        print(
            "[Step 3 - Rectangular cut]",
            "PASS" if (abs(bb3.xlen - d_base) < 1e-6 and abs(bb3.zlen - (h_base + h_boss)) < 1e-6) else "MISMATCH",
        )
    
        # --- Final object verification ---
        TOL = 1e-5
        s = result.val()
        bb = s.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - d_base) < TOL, f"Overall X length: expected {d_base}, got {bb.xlen}"
        assert abs(bb.ylen - d_base) < TOL, f"Overall Y length: expected {d_base}, got {bb.ylen}"
        assert abs(bb.zlen - (h_base + h_boss)) < TOL, f"Overall Z length: expected {h_base + h_boss}, got {bb.zlen}"
    
        # Cylindrical faces: outer cylinder + boss cylinder
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2 (outer + boss), got {cyl_faces}"
    
        # Rectangle cut should not affect top of boss: point at boss top center should be inside solid
        top_center_point = (0, 0, h_base + h_boss - 1e-4)
        assert s.isInside(top_center_point, tolerance=1e-6), f"Boss top center point should be inside solid: {top_center_point}"
    
        # Cut existence: pick a point near the rectangle center within base thickness; it should be OUTSIDE solid
        # Use z midway in base thickness so we are checking the cut region (not above base).
        cut_probe_point = (rect_center_x, 0.0, h_base / 2.0)
        assert not s.isInside(cut_probe_point, tolerance=1e-6), f"Cut probe point should be removed (outside solid): {cut_probe_point}"
    
        # Padding check: the rectangle's right edge should be at x = r_base - pad_from_edge
        # Verify a point just inside that right edge (but within the cut) is outside.
        eps = 1e-4
        right_edge_probe = (rect_xmax - eps, 0.0, h_base / 2.0)
        assert not s.isInside(right_edge_probe, tolerance=1e-6), (
            f"Right-edge probe should be in cut (outside solid). "
            f"Expected right cut edge near x={rect_xmax}, probe={right_edge_probe}"
        )
        # And a point just to the right of the cut edge (toward the cylinder boundary) should be inside the base material
        outside_cut_but_inside_cyl = (rect_xmax + eps, 0.0, h_base / 2.0)
        assert s.isInside(outside_cut_but_inside_cyl, tolerance=1e-6), (
            f"Point just outside cut edge should remain solid. "
            f"Expected padding to cylinder edge of {pad_from_edge}, probe={outside_cut_but_inside_cyl}"
        )
    
        # Volume sanity: within 10% of the approximate expected volume (accounts for potential partial overlap nuances)
        vol = s.Volume()
        rel_err = abs(vol - expected_vol3_approx) / expected_vol2
        assert rel_err < 0.10, (
            f"Volume sanity: expected approx {expected_vol3_approx}, got {vol}, "
            f"relative error vs pre-cut volume {rel_err:.3f} (limit 0.10)"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00520671/gpt_generated.stl')
