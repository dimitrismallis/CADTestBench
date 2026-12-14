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
        length = 0.66788
        width = 0.75
        height = 0.32847
    
        # --- Step 1: Create a centered rectangular prism (extruded rectangle) ---
        # Using box() yields a rectangular solid centered at the origin by default.
        result = cq.Workplane("XY").box(length, width, height, centered=True)
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - length) < TOL, f"X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Y width: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z height: expected {height}, got {bb.zlen}"
    
        # Centered at origin (in XY plane, and also in Z due to centered box)
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL, f"Center XY: expected (0,0), got ({c.x},{c.y})"
        assert abs(c.z) < TOL, f"Center Z: expected 0 (centered solid), got {c.z}"
    
        # Extents symmetric about origin
        assert abs(bb.xmin + length / 2) < TOL and abs(bb.xmax - length / 2) < TOL, (
            f"X extents: expected [{-length/2},{length/2}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin + width / 2) < TOL and abs(bb.ymax - width / 2) < TOL, (
            f"Y extents: expected [{-width/2},{width/2}], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin + height / 2) < TOL and abs(bb.zmax - height / 2) < TOL, (
            f"Z extents: expected [{-height/2},{height/2}], got [{bb.zmin},{bb.zmax}]"
        )
    
        # Topology: rectangular prism should have 1 solid, 6 planar faces, 12 straight edges, 8 vertices
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.edges("%Line").size() == 12, f"Line edges: expected 12, got {result.edges('%Line').size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Volume
        expected_vol = length * width * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00006863/gpt_generated.stl')
