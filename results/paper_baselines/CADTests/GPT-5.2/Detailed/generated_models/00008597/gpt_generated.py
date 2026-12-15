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
        # --- Step 1: Create the base sketch on the XY plane (1.5 x 1.5 square) ---
        # Using rect() creates a centered rectangle on the current workplane by default.
        # --- Step 2: Extrude the square to height 0.75 along +Z ---
        result = cq.Workplane("XY").rect(1.5, 1.5).extrude(0.75)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - 1.5) < TOL, f"X length: expected 1.5, got {bb.xlen}"
        assert abs(bb.ylen - 1.5) < TOL, f"Y length: expected 1.5, got {bb.ylen}"
        assert abs(bb.zlen - 0.75) < TOL, f"Z height: expected 0.75, got {bb.zlen}"
    
        # Placement checks: should be centered in X/Y at origin, extruded from Z=0 to Z=0.75
        assert abs((bb.xmin + bb.xmax) / 2) < TOL, f"X center: expected 0, got {(bb.xmin + bb.xmax)/2}"
        assert abs((bb.ymin + bb.ymax) / 2) < TOL, f"Y center: expected 0, got {(bb.ymin + bb.ymax)/2}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - 0.75) < TOL, f"Z max: expected 0.75, got {bb.zmax}"
    
        # Volume
        expected_vol = 1.5 * 1.5 * 0.75
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-5, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Topology sanity: a rectangular prism should have 1 solid and 6 planar faces
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Center of mass should be at (0,0,0.375)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL and abs(com.y - 0.0) < TOL, f"COM XY: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - 0.375) < TOL, f"COM Z: expected 0.375, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00008597/gpt_generated.stl')
