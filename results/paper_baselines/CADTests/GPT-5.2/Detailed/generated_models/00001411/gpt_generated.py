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
        # --- Step 1: Parameters ---
        h = 1.5
        r = 0.014425
    
        # --- Step 2: Create cylinder (axis along +Z) ---
        # CadQuery cylinder is centered about the workplane origin by default.
        result = cq.Workplane("XY").cylinder(height=h, radius=r)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.zlen - h) < TOL, f"Height (Z): expected {h}, got {bb.zlen}"
        assert abs(bb.xlen - 2 * r) < TOL, f"Diameter (X): expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r) < TOL, f"Diameter (Y): expected {2*r}, got {bb.ylen}"
    
        # Placement/centering (should be centered at origin)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected (~0,~0,~0), got ({c.x},{c.y},{c.z})"
        )
    
        # Volume check
        expected_vol = math.pi * (r ** 2) * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks: 1 solid, 3 faces (2 planar ends + 1 cylindrical side)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
        )
    
        # Circular edges: 2 (top and bottom rims)
        assert result.edges("%Circle").size() == 2, (
            f"Circular edges: expected 2, got {result.edges('%Circle').size()}"
        )
    
        # Check end faces are at +/- h/2 in Z
        z_top = solid.facesIntersectedByLine((0, 0, h), (0, 0, -1))[0].CenterOfBoundBox().z
        z_bot = solid.facesIntersectedByLine((0, 0, -h), (0, 0, 1))[0].CenterOfBoundBox().z
        assert abs(z_top - h/2) < TOL, f"Top face Z: expected {h/2}, got {z_top}"
        assert abs(z_bot + h/2) < TOL, f"Bottom face Z: expected {-h/2}, got {z_bot}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00001411/gpt_generated.stl')
