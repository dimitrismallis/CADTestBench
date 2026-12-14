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
        # --- Parameters (short, wide, long) ---
        L = 120.0  # long (X)
        W = 60.0   # wide (Y)
        H = 12.0   # short (Z)
    
        # --- Step 1: Create rectangular prism ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Final object verification ---
        TOL = 0.01
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Centering checks (box centered at origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Solid center: expected near (0,0,0), got ({c.x}, {c.y}, {c.z})"
        )
    
        # Topology checks for a simple rectangular prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Face type checks: all planar, no cylindrical faces
        assert result.faces("%Plane").size() == 6, (
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Volume check
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Proportions: long > wide > short
        assert L > W > H, f"Proportions: expected L>W>H, got L={L}, W={W}, H={H}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009863/gpt_generated.stl')
