import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        r = 10.0
        h = 200.0  # "long" cylinder
    
        # --- Step 1: Create long cylinder (axis along +Z) ---
        # CadQuery's cylinder is centered by default in Z about the workplane origin.
        result = cq.Workplane("XY").cylinder(h, r)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        expected_vol = math.pi * r * r * h
        print("[Step 1 - Cylinder] BoundingBox (mm): "
              f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f} "
              f"(expected ~{2*r:.3f}, {2*r:.3f}, {h:.3f})")
        print(f"[Step 1 - Cylinder] Volume (mm^3): {solid.Volume():.3f} (expected {expected_vol:.3f})")
        print(f"[Step 1 - Cylinder] Faces total: {result.faces().size()} (expected 3: 2 planar + 1 cylindrical)")
        print(f"[Step 1 - Cylinder] Planar faces: {result.faces('%Plane').size()} (expected 2)")
        print(f"[Step 1 - Cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        dims_ok = (abs(bb.xlen - 2*r) < 1e-2 and abs(bb.ylen - 2*r) < 1e-2 and abs(bb.zlen - h) < 1e-2)
        faces_ok = (result.faces().size() == 3 and result.faces('%Plane').size() == 2 and result.faces('%Cylinder').size() == 1)
        vol_ok = (abs(solid.Volume() - expected_vol) / expected_vol) < 1e-3
        print(f"[Step 1 - Cylinder] {'PASS' if (dims_ok and faces_ok and vol_ok) else 'MISMATCH: check dimensions/faces/volume'}")
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - 2 * r) < TOL, f"X size: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r) < TOL, f"Y size: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Z size: expected {h}, got {bb.zlen}"
    
        expected_vol = math.pi * r * r * h
        assert abs(solid.Volume() - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {solid.Volume()}"
        )
    
        # Topology checks (for a simple cylinder these should be stable)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Centering check (default cylinder is centered at origin)
        c = solid.Center()
        assert abs(c.x) < 1e-6 and abs(c.y) < 1e-6 and abs(c.z) < 1e-6, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00003219/gpt_generated.stl')
