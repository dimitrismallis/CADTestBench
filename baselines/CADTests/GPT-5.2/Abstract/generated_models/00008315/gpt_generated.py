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
        # --- Parameters (mm): tall, very long, very narrow ---
        length_x = 300.0   # very long
        width_y  = 10.0    # very narrow
        height_z = 120.0   # tall
    
        # --- Step 1: Create the rectangular prism (centered at origin) ---
        result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"Overall Z height: expected {height_z}, got {bb.zlen}"
    
        # Center at origin (since centered=True)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, f"Center: expected (0,0,0), got ({c.x},{c.y},{c.z})"
    
        # Volume check
        expected_vol = length_x * width_y * height_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology / face types: a box has 6 planar faces, 0 cylindrical faces
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Proportion sanity checks: ensure "very long" and "very narrow" relative to height
        assert length_x / width_y >= 20.0, f"Slenderness (X/Y): expected >= 20, got {length_x/width_y}"
        assert height_z / width_y >= 8.0, f"Slenderness (Z/Y): expected >= 8, got {height_z/width_y}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00008315/gpt_generated.stl')
