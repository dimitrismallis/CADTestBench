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
        length = 300.0         # very long
        r_inner = 12.5         # medium inner radius
        wall = 3.0
        r_outer = r_inner + wall
    
        # --- Step 1: Create the outer very-long cylinder (along Z) ---
        result = cq.Workplane("XY").cylinder(length, r_outer, centered=(True, True, False))
    
        # --- Step 2: Cut the inner cylinder to make it hollow (through all length) ---
        result = result.faces(">Z").workplane(centerOption="ProjectedOrigin").hole(2 * r_inner, depth=length)
    
        # --- Final object verification ---
        TOL = 0.05  # geometric tolerance (mm)
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        assert abs(bb.xlen - 2 * r_outer) < TOL, f"Outer diameter (X): expected {2*r_outer}, got {bb.xlen}"
        assert abs(bb.ylen - 2 * r_outer) < TOL, f"Outer diameter (Y): expected {2*r_outer}, got {bb.ylen}"
        assert abs(bb.zlen - length) < TOL, f"Length (Z): expected {length}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Base at Z=0: expected zmin 0, got {bb.zmin}"
    
        # Cylindrical faces: outer + inner = 2 (tube wall); holes add one inner cylinder face
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (inner+outer), got {cyl_faces}"
    
        # Planar faces: top annulus + bottom annulus = 2
        top_faces = result.faces(">Z").size()
        bot_faces = result.faces("<Z").size()
        assert top_faces == 1, f"Top face count: expected 1, got {top_faces}"
        assert bot_faces == 1, f"Bottom face count: expected 1, got {bot_faces}"
        assert result.faces("%Plane").size() == 2, f"Planar faces: expected 2, got {result.faces('%Plane').size()}"
    
        # Volume check against analytic tube volume
        expected_vol = math.pi * (r_outer**2 - r_inner**2) * length
        actual_vol = solid.Volume()
        rel_err = abs(actual_vol - expected_vol) / expected_vol
        assert rel_err < 0.01, f"Volume: expected {expected_vol:.3f}, got {actual_vol:.3f} (rel err {rel_err:.4f})"
    
        # Center of mass: should be on the central axis (x=y=0) and at mid-height (z=length/2)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < 1e-6, f"COM X: expected 0, got {com.x}"
        assert abs(com.y) < 1e-6, f"COM Y: expected 0, got {com.y}"
        assert abs(com.z - length / 2.0) < TOL, f"COM Z: expected {length/2.0}, got {com.z}"
    
        # Confirm hollow: point at center should be outside; point in wall should be inside
        assert not solid.isInside((0, 0, length / 2.0), tolerance=1e-6), "Hollow check: expected center point to be outside (void), but it was inside"
        assert solid.isInside((r_inner + wall / 2.0, 0, length / 2.0), tolerance=1e-6), "Wall check: expected point in wall to be inside solid, but it was outside"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00008138/gpt_generated.stl')
