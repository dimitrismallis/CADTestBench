import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        length_x = 200.0   # "large" in X
        width_y  = 120.0   # "large" in Y
        height_z = 2.0     # "marginal" extrusion thickness
    
        # --- Step 1: Create large rectangle profile on XY ---
        # --- Step 2: Extrude marginally (thin plate) in +Z ---
        result = (
            cq.Workplane("XY")
            .rect(length_x, width_y)
            .extrude(height_z)
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - length_x) < TOL, f"X length: expected {length_x}, got {bb.xlen}"
        assert abs(bb.ylen - width_y) < TOL, f"Y length: expected {width_y}, got {bb.ylen}"
        assert abs(bb.zlen - height_z) < TOL, f"Z height: expected {height_z}, got {bb.zlen}"
    
        # Placement sanity: extrude should go from z=0 to z=height_z (default for extrude from XY)
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height_z) < TOL, f"Z max: expected {height_z}, got {bb.zmax}"
    
        # Solid count
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Face topology: a rectangular prism should have 6 planar faces
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 6, f"Planar face count: expected 6, got {plane_faces}"
    
        # No curved faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical face count: expected 0, got {cyl_faces}"
    
        # Volume check
        expected_vol = length_x * width_y * height_z
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should be centered in X/Y, halfway in Z
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x - 0.0) < TOL, f"COM X: expected 0.0, got {com.x}"
        assert abs(com.y - 0.0) < TOL, f"COM Y: expected 0.0, got {com.y}"
        assert abs(com.z - height_z / 2.0) < TOL, f"COM Z: expected {height_z/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00006013/gpt_generated.stl')
