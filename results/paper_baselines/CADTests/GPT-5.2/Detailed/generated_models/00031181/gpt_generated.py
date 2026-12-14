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
        # --- Parameters (given in meters, CadQuery works in mm) ---
        L_m = 0.61135
        W_m = 0.36026
        H_m = 0.33843
    
        L = L_m * 1000.0  # mm
        W = W_m * 1000.0  # mm
        H = H_m * 1000.0  # mm
    
        # --- Step 1: Create the centered rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-3  # mm, tight tolerance since this is an exact primitive
    
        # Must be exactly one solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L} mm, got {bb.xlen} mm"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W} mm, got {bb.ylen} mm"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H} mm, got {bb.zlen} mm"
    
        # Centered at origin: bounding box center and center of mass should be (0,0,0)
        bb_ctr = solid.CenterOfBoundBox()
        assert abs(bb_ctr.x) < TOL and abs(bb_ctr.y) < TOL and abs(bb_ctr.z) < TOL, (
            f"BB center: expected (0,0,0), got ({bb_ctr.x}, {bb_ctr.y}, {bb_ctr.z})"
        )
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Volume check
        expected_vol = L * W * H  # mm^3
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-6, f"Volume: expected {expected_vol} mm^3, got {actual_vol} mm^3 (rel err {rel_err})"
    
        # Topology checks for a simple rectangular prism
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Planar faces only
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00031181/gpt_generated.stl')
