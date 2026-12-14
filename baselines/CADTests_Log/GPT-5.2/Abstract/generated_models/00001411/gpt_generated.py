import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        radius = 10.0
        height = 1000.0  # "very long"
        TOL = 1e-2
    
        # --- Step 1: Create a very long cylinder (axis along Z) ---
        result = cq.Workplane("XY").cylinder(height=height, radius=radius)
    
        # --- Debug: Step 1 ---
        solid = result.val()
        bb = solid.BoundingBox()
        actual_vol = solid.Volume()
        expected_vol = math.pi * (radius ** 2) * height
    
        print("[Step 1 - Long cylinder] BoundingBox (mm): "
              f"xlen={bb.xlen:.3f}, ylen={bb.ylen:.3f}, zlen={bb.zlen:.3f}")
        print("[Step 1 - Long cylinder] Expected BB (mm): "
              f"xlen={2*radius:.3f}, ylen={2*radius:.3f}, zlen={height:.3f}")
        print(f"[Step 1 - Long cylinder] Volume: {actual_vol:.3f} (expected {expected_vol:.3f})")
        print(f"[Step 1 - Long cylinder] Faces total: {result.faces().size()} (expected 3)")
        print(f"[Step 1 - Long cylinder] Planar faces: {result.faces('%Plane').size()} (expected 2)")
        print(f"[Step 1 - Long cylinder] Cylindrical faces: {result.faces('%Cylinder').size()} (expected 1)")
        print("[Step 1 - Long cylinder] "
              + ("PASS" if (abs(bb.xlen - 2*radius) < TOL and
                            abs(bb.ylen - 2*radius) < TOL and
                            abs(bb.zlen - height) < TOL) else "MISMATCH: dimensions wrong"))
    
        # --- Final object verification ---
        solid = result.val()
        bb = solid.BoundingBox()
        actual_vol = solid.Volume()
        expected_vol = math.pi * (radius ** 2) * height
    
        # Overall dimensions
        assert abs(bb.xlen - 2 * radius) < TOL, f"X length: expected {2*radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * radius) < TOL, f"Y length: expected {2*radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen}"
    
        # Face types: cylinder should have 3 faces (2 planar ends + 1 cylindrical side)
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Volume check (tight tolerance; analytic volume should match very closely)
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Centering check: cylinder is centered about origin by default
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00001411/gpt_generated.stl')
