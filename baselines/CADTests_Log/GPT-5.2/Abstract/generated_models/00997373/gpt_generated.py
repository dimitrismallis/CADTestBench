import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        L = 80.0   # rectangle long side (X)
        W = 30.0   # rectangle short side (Y)
        T = 6.0    # small extrusion thickness (Z)
    
        hole_d = 4.0
        hole_r = hole_d / 2.0
    
        # Holes aligned with smaller side (Y direction), towards one side (+X)
        x_edge_margin = 10.0
        hole_x = (L / 2.0) - x_edge_margin
        hole_pitch_y = 10.0
        hole_y_positions = [-hole_pitch_y, 0.0, hole_pitch_y]
    
        TOL = 1e-2
    
        # --- Step 1: Sketch rectangle and extrude ---
        result = cq.Workplane("XY").rect(L, W).extrude(T)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        exp_vol1 = L * W * T
        print("[Step 1 - Base extrude] BoundingBox (xlen,ylen,zlen): "
              f"({bb1.xlen:.2f}, {bb1.ylen:.2f}, {bb1.zlen:.2f}) expected ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 1 - Base extrude] Volume: {s1.Volume():.2f} expected {exp_vol1:.2f}")
        print(f"[Step 1 - Base extrude] Faces: {result.faces().size()} expected 6")
        print("[Step 1 - Base extrude] " +
              ("PASS" if (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - T) < TOL) else
               "MISMATCH: base dimensions incorrect"))
    
        # --- Step 2: Create three through-holes ---
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .pushPoints([(hole_x, y) for y in hole_y_positions])
            .hole(hole_d)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        cyl_faces = result.faces("%Cylinder").size()
        exp_hole_vol = 3.0 * (math.pi * (hole_r ** 2) * T)
        exp_vol2 = exp_vol1 - exp_hole_vol
        print("[Step 2 - Holes] BoundingBox (xlen,ylen,zlen): "
              f"({bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f}) expected unchanged ({L:.2f}, {W:.2f}, {T:.2f})")
        print(f"[Step 2 - Holes] Volume: {s2.Volume():.2f} expected approx {exp_vol2:.2f} (base - 3 cylindrical holes)")
        print(f"[Step 2 - Holes] Cylindrical faces: {cyl_faces} expected 3")
        print("[Step 2 - Holes] " +
              ("PASS" if (abs(bb2.xlen - L) < TOL and abs(bb2.ylen - W) < TOL and abs(bb2.zlen - T) < TOL) else
               "MISMATCH: overall dims changed unexpectedly"))
    
        # --- Debug: Step 3 (probe holes with isInside) ---
        solid_dbg = result.val()
        bb_dbg = solid_dbg.BoundingBox()
        z_mid = (bb_dbg.zmin + bb_dbg.zmax) / 2.0
        eps = 0.2
        for y in hole_y_positions:
            center_pt = (hole_x, y, z_mid)
            outside_pt = (hole_x + hole_r + eps, y, z_mid)
            inside_center = solid_dbg.isInside(center_pt, tolerance=1e-6)
            inside_outside = solid_dbg.isInside(outside_pt, tolerance=1e-6)
            print(f"[Step 3 - Hole probe] y={y:+.2f} center isInside={inside_center} (expected False), "
                  f"outside isInside={inside_outside} (expected True)")
        print("[Step 3 - Hole probe] " +
              ("PASS" if all(
                  (solid_dbg.isInside((hole_x, y, z_mid), tolerance=1e-6) is False) and
                  (solid_dbg.isInside((hole_x + hole_r + eps, y, z_mid), tolerance=1e-6) is True)
                  for y in hole_y_positions
              ) else "MISMATCH: hole void/material probing failed"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - T) < TOL, f"Overall Z thickness: expected {T}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume check
        expected_vol = exp_vol2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.03, f"Volume: expected ~{expected_vol:.2f}, got {actual_vol:.2f} (rel err {rel_err:.3f})"
    
        # Cylindrical faces check (should be 3 for 3 simple through-holes)
        cyl_count = result.faces("%Cylinder").size()
        assert cyl_count == 3, f"Expected 3 cylindrical faces for 3 holes, got {cyl_count}"
    
        # Robust hole existence/location check using containment tests
        z_mid = (bb.zmin + bb.zmax) / 2.0
        eps = 0.2
        for y in hole_y_positions:
            center_pt = (hole_x, y, z_mid)
            outside_pt = (hole_x + hole_r + eps, y, z_mid)
    
            inside_center = solid.isInside(center_pt, tolerance=1e-6)
            inside_outside = solid.isInside(outside_pt, tolerance=1e-6)
    
            assert inside_center is False, (
                f"Hole center should be void at {center_pt}, but isInside returned {inside_center}"
            )
            assert inside_outside is True, (
                f"Material should exist just outside hole at {outside_pt}, but isInside returned {inside_outside}"
            )
    
        # Holes should be towards +X side
        assert hole_x > 0, f"Holes should be towards +X side; expected hole_x > 0, got {hole_x}"
        assert abs((L/2 - hole_x) - x_edge_margin) < 1e-9, (
            f"Hole X margin mismatch: expected {x_edge_margin}, got {(L/2 - hole_x)}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00997373/gpt_generated.stl')
