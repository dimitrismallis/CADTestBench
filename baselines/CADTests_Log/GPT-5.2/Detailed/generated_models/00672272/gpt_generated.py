import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    import math
    
    def create_cad() -> cq.Workplane:
        L = 0.647727
        W = 0.051136
        H = 0.025568
    
        tab_L = L / 16.0
        tab_H = H / 3.0
    
        # --- Step 1: Base prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = result.val().BoundingBox()
        vol1 = result.val().Volume()
        exp_vol1 = L * W * H
        print("[Step 1 - Base] BoundingBox (x,y,z): "
              f"{bb1.xlen:.6f}, {bb1.ylen:.6f}, {bb1.zlen:.6f} | expected: {L:.6f}, {W:.6f}, {H:.6f}")
        print(f"[Step 1 - Base] Volume: {vol1:.9f} | expected: {exp_vol1:.9f}")
        print(f"[Step 1 - Base] Faces: {result.faces().size()} | expected: 6")
        print(f"[Step 1 - Base] PASS={abs(bb1.xlen-L)<1e-6 and abs(bb1.ylen-W)<1e-6 and abs(bb1.zlen-H)<1e-6}")
    
        # --- Step 2: Add two tabs on top at both short ends ---
        x_offset = (L / 2.0) - (tab_L / 2.0)
        z_offset = (H / 2.0) + (tab_H / 2.0)
    
        tab1 = cq.Workplane("XY").box(tab_L, W, tab_H, centered=True).translate(( x_offset, 0.0, z_offset))
        tab2 = cq.Workplane("XY").box(tab_L, W, tab_H, centered=True).translate((-x_offset, 0.0, z_offset))
    
        # Union them in
        result = result.union(tab1).union(tab2)
    
        # --- Debug: Step 2 ---
        bb2 = result.val().BoundingBox()
        vol2 = result.val().Volume()
        exp_vol2 = exp_vol1 + 2.0 * (tab_L * W * tab_H)
        print("[Step 2 - Tabs union] BoundingBox (x,y,z): "
              f"{bb2.xlen:.6f}, {bb2.ylen:.6f}, {bb2.zlen:.6f} | expected: {L:.6f}, {W:.6f}, {(H+tab_H):.6f}")
        print(f"[Step 2 - Tabs union] Volume: {vol2:.9f} | expected: {exp_vol2:.9f}")
        print(f"[Step 2 - Tabs union] Solids: {result.solids().size()} | expected: 1")
        print(f"[Step 2 - Tabs union] Faces: {result.faces().size()} | expected: >6")
        print(f"[Step 2 - Tabs union] PASS={abs(bb2.xlen-L)<1e-6 and abs(bb2.ylen-W)<1e-6 and abs(bb2.zlen-(H+tab_H))<1e-6}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - L) < 1e-6, f"Overall length X: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < 1e-6, f"Overall width Y: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - (H + tab_H)) < 1e-6, f"Overall height Z: expected {H+tab_H}, got {bb.zlen}"
    
        assert abs(bb.zmin - (-H / 2.0)) < 1e-6, f"zmin: expected {-H/2.0}, got {bb.zmin}"
        assert abs(bb.zmax - (H / 2.0 + tab_H)) < 1e-6, f"zmax: expected {H/2.0 + tab_H}, got {bb.zmax}"
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        expected_total_vol = exp_vol1 + 2.0 * (tab_L * W * tab_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) < 1e-9, f"Volume: expected {expected_total_vol}, got {actual_vol}"
    
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < 1e-9 and abs(cbb.y) < 1e-9, f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x},{cbb.y})"
    
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        assert result.faces().size() > 6, f"Face count: expected >6 after adding tabs, got {result.faces().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00672272/gpt_generated.stl')
