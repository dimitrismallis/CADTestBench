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
        length = 0.42   # X dimension
        width = 0.75    # Y dimension
        height = 0.015  # extrusion along +Z
    
        # --- Step 1: Create rectangle profile on XY ---
        # Centered at origin for symmetry
        result = cq.Workplane("XY").rect(length, width)
    
        # --- Step 2: Extrude profile by specified height ---
        result = result.extrude(height)
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        assert abs(bb.xlen - length) < TOL, f"Overall X length: expected {length}, got {bb.xlen}"
        assert abs(bb.ylen - width) < TOL, f"Overall Y length: expected {width}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z length: expected {height}, got {bb.zlen}"
    
        # Since extrude starts at z=0 and goes +Z, bbox should be [0, height] in Z
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Volume check
        expected_vol = length * width * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology checks for a simple rectangular prism
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 6, f"Face count: expected 6, got {result.faces().size()}"
        assert result.faces('%Plane').size() == 6, (
            f"Planar face count: expected 6, got {result.faces('%Plane').size()}"
        )
        assert result.faces('%Cylinder').size() == 0, (
            f"Cylindrical face count: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        # Symmetry/centering checks in X/Y; Z center should be at height/2
        c = cq.Shape.centerOfMass(solid)
        assert abs(c.x) < TOL, f"Center of mass X: expected 0, got {c.x}"
        assert abs(c.y) < TOL, f"Center of mass Y: expected 0, got {c.y}"
        assert abs(c.z - height / 2.0) < TOL, f"Center of mass Z: expected {height/2.0}, got {c.z}"
    
        # Ensure there is exactly one top and one bottom face
        assert result.faces(">Z").size() == 1, f"Top face count: expected 1, got {result.faces('>Z').size()}"
        assert result.faces("<Z").size() == 1, f"Bottom face count: expected 1, got {result.faces('<Z').size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00006013/gpt_generated.stl')
