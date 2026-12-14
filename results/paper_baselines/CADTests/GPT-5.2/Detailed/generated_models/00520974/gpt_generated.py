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
        side = 0.25
        height = 0.5
    
        # --- Step 1: Create a square profile on XY plane (centered at origin) ---
        # Using rect() creates a centered rectangle by default
        result = cq.Workplane("XY").rect(side, side)
    
        # --- Step 2: Extrude the square to the specified length in +Z ---
        result = result.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Extents (should be centered in X/Y; extrude is symmetric about sketch plane by default? In CQ, extrude goes +Z from plane.
        # Since sketch is on Z=0 plane, expected z from 0..height.
        assert abs(bb.xmin + side/2) < TOL and abs(bb.xmax - side/2) < TOL, (
            f"X extents: expected [{-side/2}, {side/2}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + side/2) < TOL and abs(bb.ymax - side/2) < TOL, (
            f"Y extents: expected [{-side/2}, {side/2}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - height) < TOL, (
            f"Z extents: expected [0, {height}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # One solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Faces/edges counts for a rectangular prism
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.edges().size() == 12, f"Edge count: expected 12, got {result.edges().size()}"
    
        # Planar faces only
        assert result.faces("%Plane").size() == 6, f"Planar faces: expected 6, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 0, f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
    
        # Volume
        expected_vol = side * side * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < TOL, f"Volume: expected {expected_vol}, got {actual_vol}"
    
        # Center of bounding box should be at (0,0,height/2)
        cbb = solid.CenterOfBoundBox()
        assert abs(cbb.x - 0.0) < TOL and abs(cbb.y - 0.0) < TOL, (
            f"CenterOfBoundBox XY: expected (0,0), got ({cbb.x},{cbb.y})"
        )
        assert abs(cbb.z - height/2) < TOL, f"CenterOfBoundBox Z: expected {height/2}, got {cbb.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00520974/gpt_generated.stl')
