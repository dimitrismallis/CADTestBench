import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        length_x = 80.0   # mm
        width_y  = 50.0   # mm
        height_z = 30.0   # mm
    
        # --- Step 1-2: Create rectangular prism (centered on origin) ---
        result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)
    
        # --- Final object verification ---
        TOL = 0.01
    
        # Must be exactly one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length_x) < TOL, f"Overall X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Overall Y length: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"Overall Z length: expected {height_z}, got {bb.zlen}"
    
        # Centering checks (symmetric about origin)
        cx = (bb.xmin + bb.xmax) / 2.0
        cy = (bb.ymin + bb.ymax) / 2.0
        cz = (bb.zmin + bb.zmax) / 2.0
        assert abs(cx) < TOL, f"Bounding box center X: expected ~0, got {cx}"
        assert abs(cy) < TOL, f"Bounding box center Y: expected ~0, got {cy}"
        assert abs(cz) < TOL, f"Bounding box center Z: expected ~0, got {cz}"
    
        # Face type/count checks for a simple prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = length_x * width_y * height_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00003558/gpt_generated.stl')
