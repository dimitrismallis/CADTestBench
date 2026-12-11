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
        s = 20.0                 # square side length (mm)
        h = 2.0 * s              # extrusion length (mm), per requirement
    
        # --- Step 1-3: Square profile and extrude ---
        result = cq.Workplane("XY").rect(s, s).extrude(h)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: should be s x s x (2s)
        assert abs(bb.xlen - s) < TOL, f"Overall X: expected {s}, got {bb.xlen}"
        assert abs(bb.ylen - s) < TOL, f"Overall Y: expected {s}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z: expected {h}, got {bb.zlen}"
    
        # Centering: rect() is centered; extrude defaults to +Z from the sketch plane at Z=0
        # So expected bounds: x,y symmetric about 0; z from 0 to h
        assert abs(bb.xmin + s/2) < TOL and abs(bb.xmax - s/2) < TOL, (
            f"X bounds: expected [{-s/2}, {s/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + s/2) < TOL and abs(bb.ymax - s/2) < TOL, (
            f"Y bounds: expected [{-s/2}, {s/2}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - h) < TOL, (
            f"Z bounds: expected [0, {h}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Volume check: prism volume = s*s*h = 2*s^3
        expected_vol = s * s * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a rectangular prism
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Faces: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edges: expected 12, got {result.edges().size()}"
        assert result.vertices().size() == 8, f"Vertices: expected 8, got {result.vertices().size()}"
    
        # Face orientation sanity: exactly one top (+Z) and one bottom (-Z) planar face
        assert result.faces(">Z").size() == 1, f"Top faces (>Z): expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom faces (<Z): expected 1, got {result.faces('<Z').size()}"
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
    
        # Centroid: should be at (0, 0, h/2)
        c = solid.Center()
        assert abs(c.x - 0.0) < TOL and abs(c.y - 0.0) < TOL and abs(c.z - h/2) < TOL, (
            f"Center: expected (0,0,{h/2}), got ({c.x},{c.y},{c.z})"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00520974/gpt_generated.stl')
