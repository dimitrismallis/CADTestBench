import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        radius = 10.0
        height = 20.0
    
        # --- Step 1: Create a circle sketch on XY ---
        # --- Step 2: Extrude the sketch upward to make a cylinder ---
        result = cq.Workplane("XY").circle(radius).extrude(height)
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: diameter in X/Y, height in Z
        assert abs(bb.xlen - 2 * radius) < TOL, f"X length: expected {2*radius}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * radius) < TOL, f"Y length: expected {2*radius}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Z length: expected {height}, got {bb.zlen}"
    
        # Centering: cylinder should be centered at X=0, Y=0; base on Z=0 and top on Z=height
        assert abs(bb.xmin + radius) < TOL and abs(bb.xmax - radius) < TOL, (
            f"X extents: expected [{-radius}, {radius}], got [{bb.xmin}, {bb.xmax}]"
        )
        assert abs(bb.ymin + radius) < TOL and abs(bb.ymax - radius) < TOL, (
            f"Y extents: expected [{-radius}, {radius}], got [{bb.ymin}, {bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - height) < TOL, (
            f"Z extents: expected [0, {height}], got [{bb.zmin}, {bb.zmax}]"
        )
    
        # Volume check vs analytic cylinder volume
        expected_vol = math.pi * radius * radius * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology/face types: 2 planar (top/bottom) + 1 cylindrical side face
        assert result.faces("%Plane").size() == 2, (
            f"Planar face count: expected 2, got {result.faces('%Plane').size()}"
        )
        assert result.faces("%Cylinder").size() == 1, (
            f"Cylindrical face count: expected 1, got {result.faces('%Cylinder').size()}"
        )
        assert result.faces().size() == 3, (
            f"Total face count: expected 3, got {result.faces().size()}"
        )
    
        # Center of mass should be at (0, 0, height/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"COM Y: expected 0, got {com.y}"
        assert abs(com.z - height / 2.0) < TOL, f"COM Z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00000007/gpt_generated.stl')
