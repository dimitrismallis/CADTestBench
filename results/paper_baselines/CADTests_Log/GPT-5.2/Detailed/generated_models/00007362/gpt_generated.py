import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        L = 0.75
        W = 0.06429
        H = 0.03929
    
        # --- Step 1: Create centered rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        center = solid.Center()
    
        expected_vol = L * W * H
    
        print("[Step 1 - Rectangular prism] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Rectangular prism] Expected dims (L, W, H): "
              f"({L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 1 - Rectangular prism] Center: ({center.x:.6f}, {center.y:.6f}, {center.z:.6f}) (expected: 0,0,0)")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.12f} (expected: {expected_vol:.12f})")
        print(f"[Step 1 - Rectangular prism] Faces: {result.faces().size()} (expected: 6)")
        dims_ok = (abs(bb.xlen - L) < 1e-6) and (abs(bb.ylen - W) < 1e-6) and (abs(bb.zlen - H) < 1e-6)
        center_ok = (abs(center.x) < 1e-9) and (abs(center.y) < 1e-9) and (abs(center.z) < 1e-9)
        faces_ok = (result.faces().size() == 6)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-9
        print(f"[Step 1 - Rectangular prism] "
              f"{'PASS' if (dims_ok and center_ok and faces_ok and vol_ok) else 'MISMATCH: check dims/center/faces/volume'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
        center = solid.Center()
        vol = solid.Volume()
    
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        assert abs(center.x) < 1e-9 and abs(center.y) < 1e-9 and abs(center.z) < 1e-9, \
            f"Center: expected (0,0,0), got ({center.x},{center.y},{center.z})"
    
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) < 1e-12, f"Volume: expected {expected_vol}, got {vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00007362/gpt_generated.stl')
