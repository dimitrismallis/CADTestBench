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
        diameter = 1.5
        radius = diameter / 2.0
        height = 0.440903
    
        # --- Step 1: Create cylinder along Z (default) centered at origin ---
        cyl_z = cq.Workplane("XY").cylinder(height, radius)
    
        # --- Step 2: Rotate cylinder so its axis aligns with X-axis (Z -> X) ---
        # Rotate 90 degrees about global Y axis.
        result = cyl_z.rotate((0, 0, 0), (0, 1, 0), 90)
    
        # --- Final object verification ---
        TOL = 1e-5
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box: length along X equals height; Y and Z extents equal diameter
        assert abs(bb.xlen - height) < 1e-4, f"X length: expected {height}, got {bb.xlen}"
        assert abs(bb.ylen - diameter) < 1e-4, f"Y length: expected {diameter}, got {bb.ylen}"
        assert abs(bb.zlen - diameter) < 1e-4, f"Z length: expected {diameter}, got {bb.zlen}"
    
        # Center of bounding box and center of mass should be at origin (symmetry)
        cbb = solid.CenterOfBoundBox()
        com = cq.Shape.centerOfMass(solid)
        assert abs(cbb.x) < TOL and abs(cbb.y) < TOL and abs(cbb.z) < TOL, (
            f"CenterOfBoundBox: expected (0,0,0), got ({cbb.x},{cbb.y},{cbb.z})"
        )
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"CenterOfMass: expected (0,0,0), got ({com.x},{com.y},{com.z})"
        )
    
        # Topology expectations: 1 solid, 3 faces (2 planar caps + 1 cylindrical mantle)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
        assert result.faces().size() == 3, f"Faces: expected 3, got {result.faces().size()}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
        assert result.faces("%Cylinder").size() == 1, f"Cylindrical faces: expected 1, got {result.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = math.pi * (radius ** 2) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670106/gpt_generated.stl')
