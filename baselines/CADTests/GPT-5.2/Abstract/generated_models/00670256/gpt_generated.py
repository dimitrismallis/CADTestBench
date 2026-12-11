import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        outer_len = 60.0   # X
        outer_wid = 30.0   # Y
        height    = 20.0   # Z (pipe length along Z)
        wall      = 3.0    # uniform wall thickness
    
        assert 2 * wall < outer_len and 2 * wall < outer_wid, "Wall too thick for given outer dimensions"
    
        inner_len = outer_len - 2 * wall
        inner_wid = outer_wid - 2 * wall
    
        # --- Step 1: Create the outer solid block (outer envelope of the pipe) ---
        result = cq.Workplane("XY").box(outer_len, outer_wid, height, centered=True)
    
        # --- Step 2: Cut the inner void all the way through to make it a pipe (open ends) ---
        # Cut a slightly taller inner box to ensure a clean through-cut.
        result = result.cut(
            cq.Workplane("XY").box(inner_len, inner_wid, height + 2.0, centered=True)
        )
    
        # --- Final object verification ---
        TOL = 0.01
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall bounding box
        assert abs(bb.xlen - outer_len) < TOL, f"Overall X: expected {outer_len}, got {bb.xlen}"
        assert abs(bb.ylen - outer_wid) < TOL, f"Overall Y: expected {outer_wid}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
    
        # Single solid expected
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Face topology: rectangular tube has 10 planar faces (4 outer sides + 4 inner sides + 2 end-ring faces)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10, got {plane_faces}"
    
        # No cylindrical faces expected
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Center of mass should be at origin due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x:.4f},{com.y:.4f},{com.z:.4f})"
        )
    
        # Volume check: outer box minus inner box (inner cut is through)
        expected_vol = (outer_len * outer_wid * height) - (inner_len * inner_wid * height)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f}"
        )
    
        # Quick "pipe-ness" containment sanity:
        # point near center should be void (not inside); point in wall should be solid (inside)
        assert not solid.isInside((0, 0, 0), tolerance=1e-6), "Void check: expected center to be empty (not inside solid)"
        assert solid.isInside((outer_len/2 - wall/2, 0, 0), tolerance=1e-6), (
            "Wall check: expected point within wall thickness to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670256/gpt_generated.stl')
