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
        # --- Parameters (mm) ---
        outer_d = 120.0      # very large diameter
        height = 12.0        # short cylinder
        cutout_d = 10.0      # small central cutout
    
        outer_r = outer_d / 2.0
        cutout_r = cutout_d / 2.0
    
        # --- Step 1: Base short, large-diameter cylinder ("puck") ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Small circular cutout at center, through all ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(cutout_d)
    
        # --- Final object verification ---
        TOL = 1e-2
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X diameter: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y diameter: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall height Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Bottom at Z=0: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Top at Z=height: expected {height}, got {bb.zmax}"
    
        # Centering / symmetry checks
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL, f"COM XY near origin: expected (0,0), got ({com.x},{com.y})"
        assert abs(com.z - height / 2.0) < TOL, f"COM Z mid-height: expected {height/2.0}, got {com.z}"
    
        # Topology sanity: one solid
        assert result.solids().size() == 1, f"Solid count: expected 1, got {result.solids().size()}"
    
        # Cylindrical faces: outer wall + inner hole wall = 2
        cyl_faces = result.faces("%CYLINDER").size()
        assert cyl_faces == 2, f"Cylindrical face count: expected 2 (outer+inner), got {cyl_faces}"
    
        # Planar faces: top and bottom annular faces = 2
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top face count: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom face count: expected 1, got {bot_faces}"
    
        # Volume check: outer cylinder minus inner cylinder
        expected_vol = math.pi * (outer_r**2 - cutout_r**2) * height
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.005, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4%})"
    
        # Hole existence checks using point containment (robust):
        midz = height / 2.0
        assert solid.isInside((0.0, 0.0, midz), tolerance=1e-6) is False, (
            "Center point should be empty due to through-hole: expected outside/False, got inside/True"
        )
    
        # Pick a point in the annulus between hole and outer radius; should be inside material
        test_r = (cutout_r + outer_r) / 2.0
        assert solid.isInside((test_r, 0.0, midz), tolerance=1e-6) is True, (
            f"Annulus point should be solid: expected inside/True at r={test_r}, got outside/False"
        )
    
        # And a point outside outer diameter should be outside
        assert solid.isInside((outer_r + 1.0, 0.0, midz), tolerance=1e-6) is False, (
            "Point outside outer radius should be outside: expected outside/False, got inside/True"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009044/gpt_generated.stl')
