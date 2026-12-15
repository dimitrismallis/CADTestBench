import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        cyl_d = 60.0     # large diameter
        cyl_r = cyl_d / 2
        cyl_h = 12.0     # short
    
        bar_len = 70.0   # slightly longer than cylinder diameter
        bar_w   = 12.0   # narrow
        bar_h   = 8.0    # short
    
        # Place bar so its bottom face is exactly on the cylinder top face (tangent, no overlap)
        bar_zc = (cyl_h / 2.0) + (bar_h / 2.0)
    
        TOL = 1e-2
    
        # --- Step 1: Cylinder (short, large diameter) ---
        cyl = cq.Workplane("XY").cylinder(cyl_h, cyl_r)
    
        # --- Debug: Step 1 ---
        cyl_s = cyl.val()
        bb = cyl_s.BoundingBox()
        expected_vol_cyl = math.pi * (cyl_r ** 2) * cyl_h
        print("[Step 1 - Cylinder] BoundingBox (x,y,z): "
              f"{bb.xlen:.2f}, {bb.ylen:.2f}, {bb.zlen:.2f} (expected: {cyl_d:.2f}, {cyl_d:.2f}, {cyl_h:.2f})")
        print(f"[Step 1 - Cylinder] Volume: {cyl_s.Volume():.2f} (expected: {expected_vol_cyl:.2f})")
        print(f"[Step 1 - Cylinder] Faces: {cyl.faces().size()} (expected: typically 3)")
        print("[Step 1 - Cylinder] Cylindrical faces: "
              f"{cyl.faces('%Cylinder').size()} (expected: 1)")
        print("[Step 1 - Cylinder] " +
              ("PASS" if (abs(bb.xlen - cyl_d) < TOL and abs(bb.ylen - cyl_d) < TOL and abs(bb.zlen - cyl_h) < TOL)
               else "MISMATCH: cylinder dims"))
    
        # --- Step 2: Rectangular prism (short & narrow, length slightly longer than cylinder) ---
        bar = (
            cq.Workplane("XY")
            .box(bar_len, bar_w, bar_h, centered=True)
            .translate((0, 0, bar_zc))
        )
    
        # --- Debug: Step 2 ---
        bar_s = bar.val()
        bb2 = bar_s.BoundingBox()
        expected_vol_bar = bar_len * bar_w * bar_h
        print("[Step 2 - Bar] BoundingBox (x,y,z): "
              f"{bb2.xlen:.2f}, {bb2.ylen:.2f}, {bb2.zlen:.2f} (expected: {bar_len:.2f}, {bar_w:.2f}, {bar_h:.2f})")
        print(f"[Step 2 - Bar] Z range: {bb2.zmin:.2f} .. {bb2.zmax:.2f} (expected bottom ~ {cyl_h/2:.2f})")
        print(f"[Step 2 - Bar] Volume: {bar_s.Volume():.2f} (expected: {expected_vol_bar:.2f})")
        print(f"[Step 2 - Bar] Faces: {bar.faces().size()} (expected: 6)")
        print("[Step 2 - Bar] " +
              ("PASS" if (abs(bb2.xlen - bar_len) < TOL and abs(bb2.ylen - bar_w) < TOL and abs(bb2.zlen - bar_h) < TOL
                         and abs(bb2.zmin - (cyl_h/2.0)) < TOL)
               else "MISMATCH: bar dims/placement"))
    
        # --- Step 3: Union (bar sitting on cylinder) ---
        result = cyl.union(bar)
    
        # --- Debug: Step 3 ---
        res_s = result.val()
        bb3 = res_s.BoundingBox()
        print("[Step 3 - Union] BoundingBox (x,y,z): "
              f"{bb3.xlen:.2f}, {bb3.ylen:.2f}, {bb3.zlen:.2f}")
        print(f"[Step 3 - Union] Volume: {res_s.Volume():.2f}")
        print(f"[Step 3 - Union] Solids: {result.solids().size()} (expected: 1)")
        print(f"[Step 3 - Union] Faces total: {result.faces().size()} (informational)")
        exp_x, exp_y, exp_z = bar_len, cyl_d, cyl_h + bar_h
        print("[Step 3 - Union] Expected BB approx (x,y,z): "
              f"{exp_x:.2f}, {exp_y:.2f}, {exp_z:.2f}")
        print("[Step 3 - Union] " +
              ("PASS" if (abs(bb3.xlen - exp_x) < TOL and abs(bb3.ylen - exp_y) < TOL and abs(bb3.zlen - exp_z) < TOL)
               else "MISMATCH: union BB differs from expectation"))
    
        # --- Final object verification ---
        final = result
        s = final.val()
        bbF = s.BoundingBox()
    
        # Single solid check
        assert final.solids().size() == 1, f"Expected 1 solid after union, got {final.solids().size()}"
    
        # Overall dimensions (deterministic with this layout)
        assert abs(bbF.xlen - bar_len) < TOL, f"Overall X length: expected {bar_len}, got {bbF.xlen}"
        assert abs(bbF.ylen - cyl_d) < TOL, f"Overall Y length: expected {cyl_d}, got {bbF.ylen}"
        assert abs(bbF.zlen - (cyl_h + bar_h)) < TOL, f"Overall Z length: expected {cyl_h + bar_h}, got {bbF.zlen}"
    
        # Vertical placement: bottom should be cylinder bottom, top should be bar top
        assert abs(bbF.zmin - (-cyl_h/2.0)) < TOL, f"Overall zmin: expected {-cyl_h/2.0}, got {bbF.zmin}"
        assert abs(bbF.zmax - (cyl_h/2.0 + bar_h)) < TOL, f"Overall zmax: expected {cyl_h/2.0 + bar_h}, got {bbF.zmax}"
    
        # Confirm bar sits on top (tangent): bar bottom z equals cylinder top z
        bar_bb = bar.val().BoundingBox()
        cyl_bb = cyl.val().BoundingBox()
        assert abs(bar_bb.zmin - cyl_bb.zmax) < TOL, (
            f"Expected bar bottom to sit on cylinder top; bar zmin={bar_bb.zmin}, cyl zmax={cyl_bb.zmax}"
        )
    
        # Volume sanity: since bar is tangent (no overlap), union volume should equal sum (within numeric tol).
        vol_cyl = expected_vol_cyl
        vol_bar = expected_vol_bar
        vol_union = s.Volume()
        sum_vol = vol_cyl + vol_bar
        assert abs(vol_union - sum_vol) / sum_vol < 1e-6, (
            f"Expected union volume ~= sum for tangent contact; union={vol_union}, sum={sum_vol}"
        )
    
        # Must still be larger than either individual
        assert vol_union > max(vol_cyl, vol_bar), (
            f"Union volume should exceed each individual solid; union={vol_union}, cyl={vol_cyl}, bar={vol_bar}"
        )
    
        return final
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00019015/gpt_generated.stl')
