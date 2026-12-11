import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (units as given)
        h = 1.23718
        r = 0.27226
        tol = 1e-6
    
        # --- Step 1: Create cylinder (radius r, height h) ---
        result = cq.Workplane("XY").cylinder(h, r)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_x = 2 * r
        expected_y = 2 * r
        expected_z = h
        expected_vol = math.pi * (r ** 2) * h
    
        print("[Step 1 - Cylinder] BoundingBox (xlen, ylen, zlen): "
              f"({bb.xlen:.6f}, {bb.ylen:.6f}, {bb.zlen:.6f})")
        print(f"[Step 1 - Cylinder] Expected (xlen, ylen, zlen): "
              f"({expected_x:.6f}, {expected_y:.6f}, {expected_z:.6f})")
        print(f"[Step 1 - Cylinder] Volume: {solid.Volume():.9f}")
        print(f"[Step 1 - Cylinder] Expected volume: {expected_vol:.9f}")
        print(f"[Step 1 - Cylinder] Face count: {result.faces().size()} (expected: 3)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected: 1)")
        dims_ok = (abs(bb.xlen - expected_x) < 1e-5 and
                   abs(bb.ylen - expected_y) < 1e-5 and
                   abs(bb.zlen - expected_z) < 1e-5)
        vol_ok = abs(solid.Volume() - expected_vol) / expected_vol < 1e-5
        faces_ok = (result.faces().size() == 3 and result.faces("%Cylinder").size() == 1)
        print(f"[Step 1 - Cylinder] {'PASS' if (dims_ok and vol_ok and faces_ok) else 'MISMATCH: check dimensions/volume/faces'}")
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * r) < 1e-5, f"X length: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r) < 1e-5, f"Y length: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < 1e-5, f"Z length (height): expected {h}, got {bb.zlen}"
    
        # Placement: centered about origin by default => z from -h/2 to +h/2, x/y symmetric
        assert abs(bb.xmin + r) < 1e-5 and abs(bb.xmax - r) < 1e-5, f"X extents: expected [-{r}, {r}], got [{bb.xmin}, {bb.xmax}]"
        assert abs(bb.ymin + r) < 1e-5 and abs(bb.ymax - r) < 1e-5, f"Y extents: expected [-{r}, {r}], got [{bb.ymin}, {bb.ymax}]"
        assert abs(bb.zmin + h/2) < 1e-5 and abs(bb.zmax - h/2) < 1e-5, f"Z extents: expected [-{h/2}, {h/2}], got [{bb.zmin}, {bb.zmax}]"
    
        # Volume
        expected_vol = math.pi * (r ** 2) * h
        assert abs(solid.Volume() - expected_vol) / expected_vol < 1e-5, (
            f"Volume: expected {expected_vol}, got {solid.Volume()}"
        )
    
        # Topology sanity checks (a simple cylinder should have 3 faces: 2 planar + 1 cylindrical)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00003219/gpt_generated.stl')
