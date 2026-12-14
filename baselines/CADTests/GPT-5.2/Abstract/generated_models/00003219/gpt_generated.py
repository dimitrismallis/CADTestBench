import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import sys, os
    import math
    import numpy as np
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        radius = 5.0
        height = 120.0  # "long" cylinder
    
        # --- Step 1: Create the long cylinder (axis along +Z) ---
        # Use cylinder primitive for robustness and clarity.
        result = cq.Workplane("XY").cylinder(height=height, radius=radius)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: diameter x diameter x height
        exp_x = 2 * radius
        exp_y = 2 * radius
        exp_z = height
        assert abs(bb.xlen - exp_x) < TOL, f"Bounding box X: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Bounding box Y: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Bounding box Z: expected {exp_z}, got {bb.zlen}"
    
        # Positioned centered at origin by default
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Topology: one solid, 3 faces total (2 planar end caps + 1 cylindrical side)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, (
            f"Planar faces: expected 2 (end caps), got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1 (side wall), got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        expected_vol = math.pi * (radius ** 2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # End faces at +/- height/2 (by bounding box)
        assert abs(bb.zmax - height / 2) < TOL, f"Z max: expected {height/2}, got {bb.zmax}"
        assert abs(bb.zmin + height / 2) < TOL, f"Z min: expected {-height/2}, got {bb.zmin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00003219/gpt_generated.stl')
