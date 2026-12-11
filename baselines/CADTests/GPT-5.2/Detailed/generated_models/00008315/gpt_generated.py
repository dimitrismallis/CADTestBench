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
        # --- Parameters (units as given by prompt) ---
        L = 0.75
        W = 0.0075
        H = 0.075
    
        # --- Step 1: Create centered rectangular prism (box) ---
        result = cq.Workplane("XY").box(L, W, H, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall size checks
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Center alignment with origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected (0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Min/max extents should be symmetric about origin
        assert abs(bb.xmax + bb.xmin) < TOL, f"X symmetry: expected xmin=-xmax, got xmin={bb.xmin}, xmax={bb.xmax}"
        assert abs(bb.ymax + bb.ymin) < TOL, f"Y symmetry: expected ymin=-ymax, got ymin={bb.ymin}, ymax={bb.ymax}"
        assert abs(bb.zmax + bb.zmin) < TOL, f"Z symmetry: expected zmin=-zmax, got zmin={bb.zmin}, zmax={bb.zmax}"
    
        # Topology checks for a simple rectangular prism
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertex count: expected 8, got {result.vertices().size()}"
    
        # Volume check
        expected_vol = L * W * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00008315/gpt_generated.stl')
