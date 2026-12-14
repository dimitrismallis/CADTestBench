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
        r = 0.75
        h = 0.20923
    
        # --- Step 1: Create base circle sketch on XY plane ---
        # --- Step 2: Extrude the circle to form a cylinder of height h ---
        result = cq.Workplane("XY").circle(r).extrude(h)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - (2 * r)) < TOL, f"Overall X: expected {2*r}, got {bb.xlen}"
        assert abs(bb.ylen - (2 * r)) < TOL, f"Overall Y: expected {2*r}, got {bb.ylen}"
        assert abs(bb.zlen - h) < TOL, f"Overall Z: expected {h}, got {bb.zlen}"
    
        # Placement: extrude from Z=0 to Z=h
        assert abs(bb.zmin - 0.0) < TOL, f"zmin: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - h) < TOL, f"zmax: expected {h}, got {bb.zmax}"
    
        # Face topology: 2 planar caps + 1 cylindrical side
        n_planar = result.faces("%Plane").size()
        n_cyl = result.faces("%Cylinder").size()
        assert n_planar == 2, f"Planar faces: expected 2, got {n_planar}"
        assert n_cyl == 1, f"Cylindrical faces: expected 1, got {n_cyl}"
        assert result.faces().size() == 3, f"Total faces: expected 3, got {result.faces().size()}"
    
        # Volume check
        expected_vol = math.pi * r * r * h
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Centering / symmetry check via center of mass
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - (h / 2.0)) < TOL, f"Center of mass Z: expected {h/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00000007/gpt_generated.stl')
