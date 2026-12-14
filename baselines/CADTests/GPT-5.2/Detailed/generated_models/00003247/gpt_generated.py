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
        # --- Step 1: Define parameters (units as given by prompt) ---
        length_x = 0.3
        width_y = 0.7
        height_z = 0.3
    
        # --- Step 2: Create the rectangular prism (centered at origin) ---
        result = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - length_x) < TOL, f"BoundingBox X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"BoundingBox Y width: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"BoundingBox Z height: expected {height_z}, got {bb.zlen}"
    
        # Ensure centered about origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Topology checks for a simple box
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices count: expected 8, got {result.vertices().size()}"
    
        # Face orientation checks: should have one top and one bottom planar face
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Volume check
        expected_vol = length_x * width_y * height_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < TOL, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00003247/gpt_generated.stl')
