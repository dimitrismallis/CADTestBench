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
        # --- Parameters ---
        width = 20.0
        length = 2.0 * width   # per requirement: length is twice width
        height = 10.0
    
        # --- Step 1: Sketch rectangle (length x width) on XY plane ---
        # --- Step 2: Extrude to height ---
        result = cq.Workplane("XY").rect(length, width).extrude(height)
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X (length): expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y (width): expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z (height): expected {height}, got {bb.zlen}"
    
        # Ratio check (length = 2*width)
        assert abs(bb.xlen - 2.0 * bb.ylen) < TOL, f"Length/width ratio: expected 2.0, got {bb.xlen / bb.ylen if bb.ylen else float('inf')}"
    
        # Centering: default rect is centered at origin, extrude goes +Z from XY plane
        c_bb = solid.CenterOfBoundBox()
        assert abs(c_bb.x) < TOL, f"Center X: expected 0, got {c_bb.x}"
        assert abs(c_bb.y) < TOL, f"Center Y: expected 0, got {c_bb.y}"
        assert abs(c_bb.z - height/2.0) < TOL, f"Center Z: expected {height/2.0}, got {c_bb.z}"
    
        # Face counts and types for a rectangular prism
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6 * expected_vol + 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Top and bottom faces presence
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00031181/gpt_generated.stl')
