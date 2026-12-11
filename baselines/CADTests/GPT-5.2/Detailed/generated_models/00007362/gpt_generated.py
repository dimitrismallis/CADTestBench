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
        # --- Parameters (units as given in prompt) ---
        L = 0.75
        W = 0.06429
        H = 0.03929
    
        # --- Step 1: Create centered rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Center at origin (bounding box center and center of mass)
        c_bb = solid.CenterOfBoundBox()
        assert abs(c_bb.x) < TOL and abs(c_bb.y) < TOL and abs(c_bb.z) < TOL, (
            f"BB center at origin: expected (0,0,0), got ({c_bb.x},{c_bb.y},{c_bb.z})"
        )
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass at origin: expected (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Topology expectations for a simple box
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        assert result.edges("%Line").size() == 12, f"Linear edge count: expected 12, got {result.edges('%Line').size()}"
    
        # Volume
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-8, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00007362/gpt_generated.stl')
