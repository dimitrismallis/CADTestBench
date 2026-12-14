import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        W = 20.0                 # rectangle width (Y)
        L = 1.5 * W              # rectangle length (X)
        t = 2.0                  # "marginal" extrusion thickness (Z)
        rod_x = 2.0              # small rod footprint along X
        rod_y = 2.0              # small rod footprint along Y
        rod_h = 3.0 * L          # rod height is 3x the length of the rectangle
    
        TOL = 1e-3
    
        # --- Step 1: Base thin rectangular plate (extruded rectangle) ---
        result = cq.Workplane("XY").box(L, W, t, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        exp_vol1 = L * W * t
        print("[Step 1 - Base plate] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.3f}, {bb1.ylen:.3f}, {bb1.zlen:.3f})")
        print(f"[Step 1 - Base plate] Expected dims: ({L:.3f}, {W:.3f}, {t:.3f})")
        print(f"[Step 1 - Base plate] Volume: {solid1.Volume():.3f}, Expected: {exp_vol1:.3f}")
        print(f"[Step 1 - Base plate] Faces: {result.faces().size()} (expected 6)")
        print("[Step 1 - Base plate] " + ("PASS" if
              (abs(bb1.xlen - L) < TOL and abs(bb1.ylen - W) < TOL and abs(bb1.zlen - t) < TOL)
              else "MISMATCH: base dims incorrect"))
    
        # --- Step 2: Add small rectangular rod at one top corner, extrude upward ---
        # Choose the (+X, +Y) corner of the top face. Since the plate is centered:
        # corner coordinates on top face are (L/2, W/2) in that face workplane.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .center(L/2 - rod_x/2, W/2 - rod_y/2)
            .rect(rod_x, rod_y)
            .extrude(rod_h)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        exp_vol2 = exp_vol1 + rod_x * rod_y * rod_h
        print("[Step 2 - Corner rod] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.3f}, {bb2.ylen:.3f}, {bb2.zlen:.3f})")
        print(f"[Step 2 - Corner rod] Expected overall zlen: {t + rod_h:.3f}")
        print(f"[Step 2 - Corner rod] Volume: {solid2.Volume():.3f}, Expected: {exp_vol2:.3f}")
        print(f"[Step 2 - Corner rod] Faces: {result.faces().size()} (should be > 6)")
        # Sanity: top should now be at z = t/2 + rod_h
        exp_zmax = (t/2) + rod_h
        print(f"[Step 2 - Corner rod] zmax: {bb2.zmax:.3f}, Expected zmax: {exp_zmax:.3f}")
        print("[Step 2 - Corner rod] " + ("PASS" if
              (abs(bb2.zlen - (t + rod_h)) < TOL and abs(bb2.zmax - exp_zmax) < TOL)
              else "MISMATCH: rod height/placement may be wrong"))
    
        # --- Final object verification ---
        final_solid = result.val()
        bb = final_solid.BoundingBox()
    
        # Overall dims: X and Y should remain plate L,W; Z should be t + rod_h
        assert abs(bb.xlen - L) < 1e-6, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (t + rod_h)) < 1e-6, f"Overall Z height: expected {t+rod_h}, got {bb.zlen}"
    
        # Base proportion: L ≈ 1.5 * W (exact by construction)
        assert abs(L / W - 1.5) < 1e-9, f"Base aspect ratio L/W: expected 1.5, got {L/W}"
    
        # Volume check (no cuts, just union/extrude on top face)
        expected_vol = (L * W * t) + (rod_x * rod_y * rod_h)
        got_vol = final_solid.Volume()
        assert abs(got_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {got_vol}"
        )
    
        # Confirm rod reaches intended zmax
        expected_zmax = (t / 2.0) + rod_h
        assert abs(bb.zmax - expected_zmax) < 1e-6, f"zmax: expected {expected_zmax}, got {bb.zmax}"
    
        # Confirm rod is on a corner: x/y maxima should match plate maxima (rod extends to +X/+Y edges)
        assert abs(bb.xmax - (L/2.0)) < 1e-6, f"xmax: expected {L/2.0}, got {bb.xmax}"
        assert abs(bb.ymax - (W/2.0)) < 1e-6, f"ymax: expected {W/2.0}, got {bb.ymax}"
    
        # Confirm there are no cylindrical faces (all prismatic)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Should be a single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00019066/gpt_generated.stl')
