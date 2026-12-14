import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        length_x = 120.0  # long
        width_y  = 12.0   # narrow
        height_z = 60.0   # tall
    
        # --- Step 1-2: Create the rectangular prism ---
        result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"Overall Z height: expected {height_z}, got {bb.zlen}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Volume check
        expected_vol = length_x * width_y * height_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a simple rectangular box
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, (
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.edges("%Line").size() == 12, (
            f"Straight edge count: expected 12, got {result.edges('%Line').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Centering / symmetry check: centered box should have center at origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Qualitative proportions: long, tall, narrow
        assert length_x > height_z > width_y, (
            f"Proportions: expected length_x > height_z > width_y, got "
            f"{length_x} > {height_z} > {width_y} is {length_x > height_z > width_y}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00007258/gpt_generated.stl')
