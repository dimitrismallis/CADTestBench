import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given by prompt)
        L = 0.66788   # length in X
        W = 0.75      # width in Y
        H = 0.32847   # extrusion height in +Z
        TOL = 1e-6
    
        # --- Step 1: Create centered rectangle profile on XY ---
        result = cq.Workplane("XY").rect(L, W)
    
        # --- Debug: Step 1 ---
        pending = result.val()  # expected: a Wire on the stack
        bb1 = pending.BoundingBox()
        print(f"[Step 1 - Rect profile] Stack size: {result.size()} (expected: 1)")
        print(f"[Step 1 - Rect profile] BoundingBox (wire): x={bb1.xlen:.6f}, y={bb1.ylen:.6f}, z={bb1.zlen:.6f} (expected: {L:.6f}, {W:.6f}, 0)")
        print(f"[Step 1 - Rect profile] Center (wire): {pending.Center()!s} (expected approx: (0,0,0))")
        print(f"[Step 1 - Rect profile] PASS/MISMATCH: {'PASS' if abs(bb1.xlen-L)<1e-9 and abs(bb1.ylen-W)<1e-9 else 'MISMATCH'}")
    
        # --- Step 2: Extrude rectangle to height H (creates solid) ---
        result = result.extrude(H)
    
        # --- Debug: Step 2 ---
        solid = result.val()
        bb2 = solid.BoundingBox()
        vol2 = solid.Volume()
        expected_vol = L * W * H
        print(f"[Step 2 - Extrude] BoundingBox: x={bb2.xlen:.6f}, y={bb2.ylen:.6f}, z={bb2.zlen:.6f} (expected: {L:.6f}, {W:.6f}, {H:.6f})")
        print(f"[Step 2 - Extrude] Z extents: zmin={bb2.zmin:.6f}, zmax={bb2.zmax:.6f} (expected: 0 to {H:.6f})")
        print(f"[Step 2 - Extrude] Volume: {vol2:.9f} (expected: {expected_vol:.9f})")
        print(f"[Step 2 - Extrude] Faces: total={result.faces().size()} (expected: 6 for a box-like prism)")
        print(f"[Step 2 - Extrude] Planar faces: {result.faces('%Plane').size()} (expected: 6)")
        print(
            f"[Step 2 - Extrude] PASS/MISMATCH: {'PASS' if (abs(bb2.xlen-L)<1e-9 and abs(bb2.ylen-W)<1e-9 and abs(bb2.zlen-H)<1e-9) else 'MISMATCH'}"
        )
    
        # --- Final object verification ---
        bb = result.val().BoundingBox()
        vol = result.val().Volume()
        center = cq.Shape.centerOfMass(result.val())
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Centering in XY (prism centered about origin in X and Y)
        assert abs(center.x) < TOL, f"Center of mass X: expected 0, got {center.x}"
        assert abs(center.y) < TOL, f"Center of mass Y: expected 0, got {center.y}"
    
        # Extruded upward from XY plane (base at Z=0, top at Z=H)
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom Z: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"Top Z: expected {H}, got {bb.zmax}"
    
        # Volume check
        expected_vol = L * W * H
        assert abs(vol - expected_vol) < max(TOL, expected_vol * 1e-9), f"Volume: expected {expected_vol}, got {vol}"
    
        # Face type/count sanity checks for a rectangular prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00006863/gpt_generated.stl')
