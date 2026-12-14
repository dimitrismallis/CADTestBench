import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt; treated as mm in CadQuery by default)
        d1 = 0.567213
        r1 = d1 / 2.0
        h1 = 0.5625
    
        d2 = 0.266022
        r2 = d2 / 2.0
        h2 = 0.1875
    
        TOL = 1e-4
    
        # --- Step 1: Base cylinder (D=0.567213, H=0.5625) ---
        # Start from XY plane at Z=0 and extrude upward +Z by h1
        result = cq.Workplane("XY").circle(r1).extrude(h1)
    
        # --- Debug: Step 1 ---
        s1 = result.val()
        bb1 = s1.BoundingBox()
        expected_vol1 = math.pi * (r1 ** 2) * h1
        print("[Step 1 - Base cylinder] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} "
              f"(expected approx: {d1:.6f}, {d1:.6f}, {h1:.6f})")
        print(f"[Step 1 - Base cylinder] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} (expected: 0.000000, {h1:.6f})")
        print(f"[Step 1 - Base cylinder] Volume={s1.Volume():.9f} (expected: {expected_vol1:.9f})")
        print(f"[Step 1 - Base cylinder] Faces total={result.faces().size()} (expected: 3 for a cylinder)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 1)")
        step1_pass = (
            abs(bb1.xlen - d1) < 1e-3 and abs(bb1.ylen - d1) < 1e-3 and abs(bb1.zlen - h1) < 1e-3
            and abs(bb1.zmin - 0.0) < 1e-6 and abs(bb1.zmax - h1) < 1e-3
            and result.faces("%Cylinder").size() == 1
        )
        print(f"[Step 1 - Base cylinder] {'PASS' if step1_pass else 'MISMATCH: check dims/placement/face types'}")
    
        # --- Step 2: Top smaller cylinder (D=0.266022, H=0.1875) ---
        # On the top face, sketch a concentric smaller circle and extrude upward by h2
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .circle(r2)
            .extrude(h2)
        )
    
        # --- Debug: Step 2 ---
        s2 = result.val()
        bb2 = s2.BoundingBox()
        expected_vol2 = expected_vol1 + (math.pi * (r2 ** 2) * h2)
        print("[Step 2 - Add top cylinder] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} "
              f"(expected approx: {d1:.6f}, {d1:.6f}, {h1+h2:.6f})")
        print(f"[Step 2 - Add top cylinder] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected: 0.000000, {h1+h2:.6f})")
        print(f"[Step 2 - Add top cylinder] Volume={s2.Volume():.9f} (expected: {expected_vol2:.9f})")
        print(f"[Step 2 - Add top cylinder] Faces total={result.faces().size()} (expected: 5 for two-tier shape)")
        print(f"[Step 2 - Add top cylinder] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 2)")
        step2_pass = (
            abs(bb2.xlen - d1) < 1e-3 and abs(bb2.ylen - d1) < 1e-3 and abs(bb2.zlen - (h1 + h2)) < 1e-3
            and abs(bb2.zmin - 0.0) < 1e-6 and abs(bb2.zmax - (h1 + h2)) < 1e-3
            and result.faces("%Cylinder").size() == 2
        )
        print(f"[Step 2 - Add top cylinder] {'PASS' if step2_pass else 'MISMATCH: check stacking/union/face counts'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - d1) < 1e-3, f"Overall X size: expected {d1}, got {bb.xlen}"
        assert abs(bb.ylen - d1) < 1e-3, f"Overall Y size: expected {d1}, got {bb.ylen}"
        assert abs(bb.zlen - (h1 + h2)) < 1e-3, f"Overall Z size: expected {h1+h2}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < 1e-6, f"Overall zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (h1 + h2)) < 1e-3, f"Overall zmax: expected {h1+h2}, got {bb.zmax}"
    
        # Face type checks (deterministic for this simple solid)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two outer curved surfaces), got {cyl_faces}"
        assert plane_faces == 3, f"Planar faces: expected 3 (bottom, top, and step annulus), got {plane_faces}"
        assert result.faces().size() == 5, f"Total faces: expected 5, got {result.faces().size()}"
    
        # Volume check (sum of both cylinders; no overlap volume)
        expected_total_vol = expected_vol2
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_total_vol) / expected_total_vol if expected_total_vol != 0 else 0.0
        assert rel_err < 1e-3, (
            f"Volume: expected {expected_total_vol} (base + top cyl), got {actual_vol}, rel_err={rel_err}"
        )
    
        # Centering check: model should be centered on X/Y around origin
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL, f"XY centering: expected near (0,0), got ({cbb.x},{cbb.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00995843/gpt_generated.stl')
