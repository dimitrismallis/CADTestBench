import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        diameter = 200.0   # "very large" diameter
        radius = diameter / 2.0
        height = 10.0      # "short" height
    
        # --- Step 1: Create short, large-diameter cylinder ---
        # Cylinder axis is +Z, centered on origin by default (extends +/- height/2 in Z)
        result = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol = math.pi * (radius ** 2) * height
        print("[Step 1 - Cylinder] BoundingBox (mm): "
              f"x={bb.xlen:.2f}, y={bb.ylen:.2f}, z={bb.zlen:.2f} | expected ~ {diameter:.2f}, {diameter:.2f}, {height:.2f}")
        print(f"[Step 1 - Cylinder] Volume (mm^3): {solid.Volume():.2f} | expected ~ {expected_vol:.2f}")
        print(f"[Step 1 - Cylinder] Face count: {result.faces().size()} | expected: 3 (2 planar ends + 1 cylindrical side)")
        print(f"[Step 1 - Cylinder] Planar faces: {result.faces('%Plane').size()} | expected: 2")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} | expected: 1")
        ok_dims = (abs(bb.xlen - diameter) < 1e-2 and abs(bb.ylen - diameter) < 1e-2 and abs(bb.zlen - height) < 1e-2)
        ok_faces = (result.faces('%Plane').size() == 2 and result.faces('%Cylinder').size() == 1)
        ok_vol = (abs(solid.Volume() - expected_vol) / expected_vol) < 1e-3
        print(f"[Step 1 - Cylinder] {'PASS' if (ok_dims and ok_faces and ok_vol) else 'MISMATCH: check dimensions/faces/volume'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        VOL_REL_TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - diameter) < TOL, f"X size: expected {diameter}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < TOL, f"Y size: expected {diameter}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Face types/counts for a simple cylinder
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Volume
        expected_vol = math.pi * (radius ** 2) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < VOL_REL_TOL, (
            f"Volume: expected ~{expected_vol}, got {actual_vol}"
        )
    
        # Sanity: center should be at/near origin for default centered cylinder
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, f"Center: expected near (0,0,0), got {c.toTuple()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00670106/gpt_generated.stl')
