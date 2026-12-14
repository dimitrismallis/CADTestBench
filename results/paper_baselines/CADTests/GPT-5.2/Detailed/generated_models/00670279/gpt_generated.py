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
        height = 0.26068
        outer_d = 1.5
        side_reduction = 0.013033  # reduced from both sides of OD to get ID
    
        inner_d = outer_d - 2.0 * side_reduction
        assert inner_d > 0, "Computed inner diameter must be positive"
    
        outer_r = outer_d / 2.0
        inner_r = inner_d / 2.0
    
        # --- Step 1: Create annular profile on XZ plane (extrusion axis is global Y) ---
        # --- Step 2: Extrude symmetrically along Y to total height ---
        result = (
            cq.Workplane("XZ")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(height / 2.0, both=True)  # total length becomes height
        )
    
        # --- Final object verification ---
        TOL = 1e-4
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions:
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X length: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.zlen - outer_d) < TOL, f"Overall Z length: expected {outer_d}, got {bb.zlen}"
        assert abs(bb.ylen - height) < TOL, f"Overall Y length (extrude): expected {height}, got {bb.ylen}"
    
        # Center of mass should be centered at origin
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Volume check (annular cylinder):
        expected_vol = math.pi * (outer_r**2 - inner_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 1e-3, f"Volume: expected {expected_vol}, got {actual_vol} (rel err {rel_err})"
    
        # Face topology checks: 2 planar end faces + 2 cylindrical faces (inner+outer)
        cyl_faces = result.faces("%Cylinder").size()
        plane_faces = result.faces("%Plane").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (end faces), got {plane_faces}"
    
        # Hole presence sanity check
        assert not solid.isInside((0, 0, 0), tolerance=1e-7), (
            "Hole check: expected center point to be outside solid (in hole)"
        )
        mid_wall_r = (inner_r + outer_r) / 2.0
        assert solid.isInside((mid_wall_r, 0, 0), tolerance=1e-7), (
            "Wall check: expected point in ring wall to be inside solid"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670279/gpt_generated.stl')
