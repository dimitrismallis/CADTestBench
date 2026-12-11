import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        L = 200.0  # length in X (long dimension)
        W = 30.0   # width in Y
        H = 20.0   # height in Z
    
        TOL = 1e-3
    
        # --- Step 1: Create long rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Debug: Step 1 ---
        obj = result.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        expected_vol = L * W * H
        face_count = result.faces().size()
    
        print("[Step 1 - Long rectangular prism]")
        print(f"[Step 1] BoundingBox (xlen, ylen, zlen): ({bb.xlen:.3f}, {bb.ylen:.3f}, {bb.zlen:.3f})")
        print(f"[Step 1] Expected dims (L, W, H):         ({L:.3f}, {W:.3f}, {H:.3f})")
        print(f"[Step 1] Volume: {vol:.3f} (expected: {expected_vol:.3f})")
        print(f"[Step 1] Faces: {face_count} (expected: 6)")
        dims_ok = (abs(bb.xlen - L) < TOL and abs(bb.ylen - W) < TOL and abs(bb.zlen - H) < TOL)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-6
        faces_ok = (face_count == 6)
        print(f"[Step 1] {'PASS' if (dims_ok and vol_ok and faces_ok) else 'MISMATCH: dims/volume/faces unexpected'}")
    
        # --- Final object verification ---
        obj = result.val()
        bb = obj.BoundingBox()
        vol = obj.Volume()
        ctr = obj.Center()
    
        assert abs(bb.xlen - L) < TOL, f"X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Z height: expected {H}, got {bb.zlen}"
    
        expected_vol = L * W * H
        assert abs(vol - expected_vol) / expected_vol < 1e-6, f"Volume: expected {expected_vol}, got {vol}"
    
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        assert abs(ctr.x) < TOL and abs(ctr.y) < TOL and abs(ctr.z) < TOL, (
            f"Center: expected near (0,0,0), got ({ctr.x}, {ctr.y}, {ctr.z})"
        )
    
        # Optional: ensure it's "long" relative to other dimensions
        assert L > 3 * W and L > 3 * H, f"Not sufficiently long: L={L}, W={W}, H={H}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00003247/gpt_generated.stl')
