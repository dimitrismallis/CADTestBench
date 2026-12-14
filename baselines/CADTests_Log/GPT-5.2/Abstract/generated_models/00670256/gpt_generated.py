import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        outer_len = 60.0   # X
        outer_wid = 30.0   # Y
        outer_hgt = 20.0   # Z
        wall = 3.0         # uniform wall thickness
    
        # Inner void dimensions
        inner_len = outer_len + 2.0  # longer than outer so ends are open after cut
        inner_wid = outer_wid - 2.0 * wall
        inner_hgt = outer_hgt - 2.0 * wall
    
        TOL = 1e-2
    
        # --- Step 1: Outer rectangular prism ---
        result = cq.Workplane("XY").box(outer_len, outer_wid, outer_hgt, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        expected_vol1 = outer_len * outer_wid * outer_hgt
        print(f"[Step 1 - Outer box] BoundingBox (x,y,z): ({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f})")
        print(f"[Step 1 - Outer box] Expected dims (x,y,z): ({outer_len:.2f}, {outer_wid:.2f}, {outer_hgt:.2f})")
        print(f"[Step 1 - Outer box] Volume: {solid1.Volume():.2f} | Expected: {expected_vol1:.2f}")
        print(f"[Step 1 - Outer box] Faces: {result.faces().size()} | Expected: 6")
        ok1 = (
            abs(bb1.xlen - outer_len) < TOL and
            abs(bb1.ylen - outer_wid) < TOL and
            abs(bb1.zlen - outer_hgt) < TOL and
            abs(solid1.Volume() - expected_vol1) / expected_vol1 < 1e-6 and
            result.faces().size() == 6
        )
        print(f"[Step 1 - Outer box] {'PASS' if ok1 else 'MISMATCH: outer box not as expected'}")
    
        # --- Step 2: Cut inner void to form rectangular pipe ---
        inner_cut = cq.Workplane("XY").box(inner_len, inner_wid, inner_hgt, centered=True)
        result = result.cut(inner_cut)
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_vol2 = expected_vol1 - (outer_len * inner_wid * inner_hgt)  # overlap in X is outer_len
        print(f"[Step 2 - Inner cut] BoundingBox (x,y,z): ({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f})")
        print(f"[Step 2 - Inner cut] Expected outer dims unchanged (x,y,z): ({outer_len:.2f}, {outer_wid:.2f}, {outer_hgt:.2f})")
        print(f"[Step 2 - Inner cut] Volume: {solid2.Volume():.2f} | Expected: {expected_vol2:.2f}")
        print(f"[Step 2 - Inner cut] Faces total: {result.faces().size()} (expect > 6 due to cavity)")
        print(f"[Step 2 - Inner cut] Planar faces: {result.faces('%Plane').size()} (expect all planar)")
        cyl_faces = result.faces("%Cylinder").size()
        print(f"[Step 2 - Inner cut] Cylindrical faces: {cyl_faces} | Expected: 0")
        ok2 = (
            abs(bb2.xlen - outer_len) < TOL and
            abs(bb2.ylen - outer_wid) < TOL and
            abs(bb2.zlen - outer_hgt) < TOL and
            cyl_faces == 0 and
            abs(solid2.Volume() - expected_vol2) / expected_vol2 < 0.02
        )
        print(f"[Step 2 - Inner cut] {'PASS' if ok2 else 'MISMATCH: pipe cut not as expected'}")
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - outer_len) < TOL, f"X length: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_wid) < TOL, f"Y width: expected {outer_wid}, got {bb.ylen}"
        assert abs(bb.zlen - outer_hgt) < TOL, f"Z height: expected {outer_hgt}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Volume check
        expected_vol = (outer_len * outer_wid * outer_hgt) - (outer_len * inner_wid * inner_hgt)
        got_vol = final_solid.Volume()
        assert abs(got_vol - expected_vol) / expected_vol < 0.02, (
            f"Volume: expected ~{expected_vol:.2f}, got {got_vol:.2f}"
        )
    
        # Hollow at center (void exists)
        assert not final_solid.isInside((0, 0, 0), tolerance=1e-6), "Center point should be hollow (not inside solid)"
    
        # Wall exists (material check)
        wall_probe = (0, outer_wid / 2 - wall / 2, 0)
        assert final_solid.isInside(wall_probe, tolerance=1e-6), (
            f"Point within side wall should be inside solid, probe={wall_probe}"
        )
    
        # Ends are open: points slightly beyond each end, on the cavity centerline, must be outside the solid.
        # If ends were capped, those points would be inside the cap material.
        end_eps = 0.5
        outside_pos = (outer_len / 2 + end_eps, 0, 0)
        outside_neg = (-outer_len / 2 - end_eps, 0, 0)
        assert not final_solid.isInside(outside_pos, tolerance=1e-6), (
            f"Open-end check (+X): expected outside at {outside_pos}"
        )
        assert not final_solid.isInside(outside_neg, tolerance=1e-6), (
            f"Open-end check (-X): expected outside at {outside_neg}"
        )
    
        # Additionally, near the end but within the wall thickness, it should be solid material
        wall_end_probe = (outer_len / 2 - 0.1, outer_wid / 2 - wall / 2, 0)
        assert final_solid.isInside(wall_end_probe, tolerance=1e-6), (
            f"End wall-material check: expected inside at {wall_end_probe}"
        )
    
        # All faces planar
        assert result.faces("%Plane").size() == result.faces().size(), (
            f"Face types: expected all planar, got planar={result.faces('%Plane').size()} total={result.faces().size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670256/gpt_generated.stl')
