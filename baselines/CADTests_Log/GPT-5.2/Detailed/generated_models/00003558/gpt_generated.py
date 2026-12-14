import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as provided by user prompt)
        L = 0.59437  # length (X)
        W = 0.44577  # width  (Y)
        H = 0.37148  # height (Z)
    
        TOL = 1e-6
    
        # --- Step 1: Create rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
        solid_count = result.solids().size()
    
        print("[Step 1 - Rectangular prism] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.8f}, {bb.ylen:.8f}, {bb.zlen:.8f})")
        print("[Step 1 - Rectangular prism] Expected dims (L, W, H): "
              f"({L:.8f}, {W:.8f}, {H:.8f})")
        print(f"[Step 1 - Rectangular prism] Volume: {vol:.12f}")
        print(f"[Step 1 - Rectangular prism] Expected volume: {expected_vol:.12f}")
        print(f"[Step 1 - Rectangular prism] Faces: {face_count} (expected: 6)")
        print(f"[Step 1 - Rectangular prism] Solids: {solid_count} (expected: 1)")
    
        dims_ok = (abs(bb.xlen - L) < 1e-9 and abs(bb.ylen - W) < 1e-9 and abs(bb.zlen - H) < 1e-9)
        vol_ok = abs(vol - expected_vol) < 1e-12
        topological_ok = (face_count == 6 and solid_count == 1)
    
        print("[Step 1 - Rectangular prism] "
              f"{'PASS' if (dims_ok and vol_ok and topological_ok) else 'MISMATCH: check dimensions/volume/topology'}")
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
    
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6 (rectangular prism), got {result.faces().size()}"
    
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) < 1e-9, f"Volume: expected {expected_vol}, got {vol}"
    
        # Centered at origin checks (since centered=True)
        c = result.val().Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00003558/gpt_generated.stl')
