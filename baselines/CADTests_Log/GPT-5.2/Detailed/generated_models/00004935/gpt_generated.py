import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        base_d = 1.5
        base_r = base_d / 2.0
        base_h = 0.114796
    
        top_d = 1.17857
        top_r = top_d / 2.0
        top_h = 0.306123
    
        # --- Step 1: Base cylinder (extrude circle) ---
        base = cq.Workplane("XY").circle(base_r).extrude(base_h)
    
        # --- Debug: Step 1 ---
        base_s = base.val()
        bb1 = base_s.BoundingBox()
        vol1 = base_s.Volume()
        exp_vol1 = math.pi * (base_r ** 2) * base_h
        print("[Step 1 - Base cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f}) "
              f"Expected: ({base_d:.6f}, {base_d:.6f}, {base_h:.6f})")
        print(f"[Step 1 - Base cylinder] zmin={bb1.zmin:.6f}, zmax={bb1.zmax:.6f} Expected: zmin=0.000000, zmax={base_h:.6f}")
        print(f"[Step 1 - Base cylinder] Volume: {vol1:.9f} Expected: {exp_vol1:.9f}")
        print(f"[Step 1 - Base cylinder] Faces: {base.faces().size()} (expect ~3: top, bottom, side)")
        print(f"[Step 1 - Base cylinder] Cylindrical faces: {base.faces('%Cylinder').size()} (expect 1)")
        print("[Step 1 - Base cylinder] " + ("PASS" if (
            abs(bb1.xlen - base_d) < 1e-6 and
            abs(bb1.ylen - base_d) < 1e-6 and
            abs(bb1.zlen - base_h) < 1e-6 and
            abs(bb1.zmin - 0.0) < 1e-6
        ) else "MISMATCH: base dimensions/placement"))
    
        # --- Step 2: Top cylinder, translate up by base height, then union ---
        top = cq.Workplane("XY").circle(top_r).extrude(top_h).translate((0, 0, base_h))
        result = base.union(top)
    
        # --- Debug: Step 2 ---
        res_s = result.val()
        bb2 = res_s.BoundingBox()
        vol2 = res_s.Volume()
        exp_vol2 = exp_vol1 + (math.pi * (top_r ** 2) * top_h)
        print("[Step 2 - Union top+base] BoundingBox (xlen, ylen, zlen): "
              f"({bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f}) "
              f"Expected: ({base_d:.6f}, {base_d:.6f}, {(base_h+top_h):.6f})")
        print(f"[Step 2 - Union top+base] zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} Expected: zmin=0.000000, zmax={(base_h+top_h):.6f}")
        print(f"[Step 2 - Union top+base] Volume: {vol2:.9f} Expected: {exp_vol2:.9f}")
        print(f"[Step 2 - Union top+base] Solids: {result.solids().size()} (expect 1)")
        print(f"[Step 2 - Union top+base] Cylindrical faces: {result.faces('%Cylinder').size()} (expect 2)")
        print(f"[Step 2 - Union top+base] Planar faces: {result.faces('%Plane').size()} (expect 4: bottom, base/top interface annulus+disk? + top)")
        print("[Step 2 - Union top+base] " + ("PASS" if (
            abs(bb2.xlen - base_d) < 1e-6 and
            abs(bb2.ylen - base_d) < 1e-6 and
            abs(bb2.zlen - (base_h + top_h)) < 1e-6 and
            abs(bb2.zmin - 0.0) < 1e-6
        ) else "MISMATCH: overall dimensions/placement"))
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        assert abs(bb.xlen - base_d) < TOL, f"Overall X length: expected {base_d}, got {bb.xlen}"
        assert abs(bb.ylen - base_d) < TOL, f"Overall Y length: expected {base_d}, got {bb.ylen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Overall zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - (base_h + top_h)) < TOL, f"Overall zmax: expected {base_h + top_h}, got {bb.zmax}"
        assert abs(bb.zlen - (base_h + top_h)) < TOL, f"Overall Z length: expected {base_h + top_h}, got {bb.zlen}"
    
        # Solid count (should be fused into one)
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Volumetric check (sum of two cylinders; they only touch at a face, no overlap volume)
        expected_total_vol = exp_vol2
        actual_total_vol = solid.Volume()
        rel_err = abs(actual_total_vol - expected_total_vol) / expected_total_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_total_vol}, got {actual_total_vol} (rel err {rel_err})"
    
        # Feature checks: two cylindrical side faces (one per cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (two cylinders), got {cyl_faces}"
    
        # Sanity: top is centered (COM x,y near 0)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"Center of mass XY: expected near (0,0), got ({com.x}, {com.y})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00004935/gpt_generated.stl')
