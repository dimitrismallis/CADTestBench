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
        side = 0.02812
        height = 0.75
    
        # --- Step 1: Create square profile on XY plane ---
        # Centered at origin by default
        result = cq.Workplane("XY").rect(side, side)
    
        # --- Step 2: Extrude the square by 0.75 units along +Z ---
        result = result.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - side) < TOL, f"Overall X length: expected {side}, got {bb.xlen}"
        assert abs(bb.ylen - side) < TOL, f"Overall Y length: expected {side}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Placement: should start at Z=0 and end at Z=height for a positive extrude from XY plane
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face types: a rectangular prism has 6 planar faces
        planar_faces = result.faces("%Plane").size()
        assert planar_faces == 6, f"Planar face count: expected 6, got {planar_faces}"
    
        # Volume
        expected_vol = side * side * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should be centered in X/Y and at mid-height in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM X: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"COM Y: expected 0.0, got {com.y}"
        assert abs(com.z - (height / 2.0)) < TOL, f"COM Z: expected {height/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00008835/gpt_generated.stl')
