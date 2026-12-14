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
        # --- Parameters (units as provided) ---
        length = 0.19091  # X
        width  = 0.01705  # Y
        height = 0.75     # Z
    
        # --- Step 1: Create centered rectangular prism ---
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        # Center at origin (bounding box centered at origin for a centered box)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected (0,0,0), got ({cbb.x}, {cbb.y}, {cbb.z})"
        )
    
        # Topology checks (deterministic for a rectangular prism)
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Volume check
        expected_vol = length * width * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-9), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Face placement sanity: top and bottom Z positions
        assert abs(bb.zmax - height / 2) < TOL, f"zmax: expected {height/2}, got {bb.zmax}"
        assert abs(bb.zmin + height / 2) < TOL, f"zmin: expected {-height/2}, got {bb.zmin}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00007258/gpt_generated.stl')
