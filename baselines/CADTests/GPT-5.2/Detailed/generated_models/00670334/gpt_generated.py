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
        # --- Parameters (units as given in prompt) ---
        L = 0.75
        W = 0.4
        H = 0.2375
        hole_d = 0.11875
        hole_r = hole_d / 2.0
    
        # --- Step 1-2: Base rectangle and extrude ---
        result = cq.Workplane("XY").rect(L, W).extrude(H)
    
        # --- Step 3: Center hole through all ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box dimensions
        assert abs(bb.xlen - L) < TOL, f"Overall X length: expected {L}, got {bb.xlen}"
        assert abs(bb.ylen - W) < TOL, f"Overall Y width: expected {W}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z height: expected {H}, got {bb.zlen}"
    
        # Centering / symmetry: part should be centered at origin in X and Y; Z from 0..H
        cx = 0.5 * (bb.xmin + bb.xmax)
        cy = 0.5 * (bb.ymin + bb.ymax)
        cz = 0.5 * (bb.zmin + bb.zmax)
        assert abs(cx - 0.0) < TOL, f"BBox center X: expected 0, got {cx}"
        assert abs(cy - 0.0) < TOL, f"BBox center Y: expected 0, got {cy}"
        assert abs(bb.zmin - 0.0) < TOL, f"BBox zmin: expected 0, got {bb.zmin}"
        assert abs(bb.zmax - H) < TOL, f"BBox zmax: expected {H}, got {bb.zmax}"
        assert abs(cz - H/2.0) < TOL, f"BBox center Z: expected {H/2.0}, got {cz}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Hole verification: one cylindrical face (the hole wall)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (through-hole wall), got {cyl_faces}"
    
        # Ensure material is removed at the centerline (point inside should be False in hole region)
        # Test point at center, mid-height: should be in void because of hole
        mid_pt = (0.0, 0.0, H / 2.0)
        assert not solid.isInside(mid_pt, tolerance=1e-7), f"Center point {mid_pt} should be inside hole (void), but isInside returned True"
    
        # Test point offset from center but within block: should be inside solid
        # Choose a point outside hole radius but well within rectangle bounds
        test_pt = (hole_r + 0.02, 0.0, H / 2.0)
        assert solid.isInside(test_pt, tolerance=1e-7), f"Point {test_pt} should be inside solid, but isInside returned False"
    
        # Volume check: rectangular prism minus cylindrical hole
        expected_vol = (L * W * H) - (math.pi * hole_r**2 * H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < 5e-4, (
            f"Volume: expected {expected_vol}, got {actual_vol} (abs diff {abs(actual_vol-expected_vol)})"
        )
    
        # Center of mass should still be on X=0, Y=0 due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected 0, got {com.y}"
        assert abs(com.z - H/2.0) < TOL, f"Center of mass Z: expected {H/2.0}, got {com.z}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670334/gpt_generated.stl')
