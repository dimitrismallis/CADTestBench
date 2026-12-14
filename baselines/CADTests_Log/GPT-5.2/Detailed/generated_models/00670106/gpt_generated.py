import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters
        dia = 1.5
        r = dia / 2.0
        h = 0.440903
    
        # --- Step 1: Create cylinder oriented along X-axis ---
        result = cq.Workplane("XY").cylinder(height=h, radius=r, direct=(1, 0, 0))
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        vol = solid.Volume()
        expected_vol = math.pi * (r ** 2) * h
    
        print("[Step 1 - Cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Cylinder] Expected (xlen, ylen, zlen): ({h:.6f}, {dia:.6f}, {dia:.6f})")
        print(f"[Step 1 - Cylinder] Volume: {vol:.9f}")
        print(f"[Step 1 - Cylinder] Expected volume: {expected_vol:.9f} (pi*r^2*h)")
        print(f"[Step 1 - Cylinder] Faces total: {result.faces().size()} (expected: 3)")
        print(f"[Step 1 - Cylinder] Planar faces: {result.faces('%Plane').size()} (expected: 2)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        dims_ok = (abs(bb.xlen - h) < 1e-6 and abs(bb.ylen - dia) < 1e-6 and abs(bb.zlen - dia) < 1e-6)
        faces_ok = (result.faces().size() == 3 and result.faces('%Plane').size() == 2 and result.faces('%Cylinder').size() == 1)
        vol_ok = abs(vol - expected_vol) / expected_vol < 1e-6
        print(f"[Step 1 - Cylinder] {'PASS' if (dims_ok and faces_ok and vol_ok) else 'MISMATCH: check dimensions/faces/volume'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: axis along X
        assert abs(bb.xlen - h) < TOL, f"X length (height along X) expected {h}, got {bb.xlen}"
        assert abs(bb.ylen - dia) < TOL, f"Y length (diameter) expected {dia}, got {bb.ylen}"
        assert abs(bb.zlen - dia) < TOL, f"Z length (diameter) expected {dia}, got {bb.zlen}"
    
        # Face types: 2 planar caps + 1 cylindrical side
        assert result.faces().size() == 3, f"Total faces expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces expected 1, got {result.faces('%Cylinder').size()}"
    
        # Volume
        expected_vol = math.pi * (r ** 2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume expected {expected_vol}, got {actual_vol}"
        )
    
        # Centering sanity: cylinder should be centered at origin by default
        c = solid.Center()
        assert abs(c.x) < 1e-9 and abs(c.y) < 1e-9 and abs(c.z) < 1e-9, f"Center expected near (0,0,0), got {c}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00670106/gpt_generated.stl')
