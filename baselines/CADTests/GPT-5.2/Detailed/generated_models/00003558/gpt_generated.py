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
        length = 0.59437  # X
        width  = 0.44577  # Y
        height = 0.37148  # Z
    
        # --- Step 1: Create the rectangular prism (centered on origin) ---
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z height: expected {height}, got {bb.zlen}"
    
        # Centering checks (symmetric about origin)
        assert abs((bb.xmin + bb.xmax) / 2.0) < TOL, f"BB center X: expected 0, got {(bb.xmin + bb.xmax)/2.0}"
        assert abs((bb.ymin + bb.ymax) / 2.0) < TOL, f"BB center Y: expected 0, got {(bb.ymin + bb.ymax)/2.0}"
        assert abs((bb.zmin + bb.zmax) / 2.0) < TOL, f"BB center Z: expected 0, got {(bb.zmin + bb.zmax)/2.0}"
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Topology sanity (box should have 6 planar faces, 12 edges, 8 vertices)
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Volume check
        expected_vol = length * width * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-9, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00003558/gpt_generated.stl')
