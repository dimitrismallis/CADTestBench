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
        # Long rectangular prism: length >> width, height
        L = 200.0  # X length
        W = 30.0   # Y width
        H = 20.0   # Z height
    
        # --- Step 1: Create the long rectangular prism (centered at origin) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Positioning (centered)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Topology counts for a simple rectangular prism
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Face type checks: all faces planar, no cylindrical faces
        assert result.faces("%Plane").size() == 6, (
            f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # "Long" sanity check: ensure length dominates
        assert L >= 3 * W and L >= 3 * H, (
            f"Longness: expected L >= 3*W and L >= 3*H, got L={L}, W={W}, H={H}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00003247/gpt_generated.stl')
