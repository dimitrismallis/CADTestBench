import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        diameter = 200.0   # very large diameter
        height = 10.0      # short cylinder
        radius = diameter / 2.0
    
        # --- Step 1: Create short, large-diameter cylinder ---
        result = cq.Workplane("XY").cylinder(height=height, radius=radius)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - diameter) < TOL, f"X size: expected {diameter}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < TOL, f"Y size: expected {diameter}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z size: expected {height}, got {bb.zlen}"
    
        # Centering checks (default cylinder is centered at origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Face topology checks: 2 planar caps + 1 cylindrical side
        cyl_faces = result.faces("%CYLINDER").size()
        plane_faces = result.faces("%PLANE").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1, got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2, got {plane_faces}"
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
    
        # Volume check
        expected_vol = math.pi * (radius ** 2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-4, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Quick sanity: exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670106/gpt_generated.stl')
