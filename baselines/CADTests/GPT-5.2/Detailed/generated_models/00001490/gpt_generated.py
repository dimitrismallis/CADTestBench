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
        H = 0.48649
        R = 0.75
        hole_d = 0.243243243243244
        hole_r = hole_d / 2.0
    
        # --- Step 1: Base cylinder (axis along Z) ---
        result = cq.Workplane("XY").cylinder(H, R)
    
        # --- Step 2: Central circular cutout through entire height ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-4
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Bounding box checks
        expected_d = 2 * R
        assert abs(bb.xlen - expected_d) < TOL, f"Overall X (diameter): expected {expected_d}, got {bb.xlen}"
        assert abs(bb.ylen - expected_d) < TOL, f"Overall Y (diameter): expected {expected_d}, got {bb.ylen}"
        assert abs(bb.zlen - H) < TOL, f"Overall Z (height): expected {H}, got {bb.zlen}"
    
        # Volume check (outer cylinder minus inner cylinder)
        expected_vol = math.pi * (R**2 - hole_r**2) * H
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-6, expected_vol * 1e-4), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Topology / face type checks:
        # Faces: outer cylindrical + inner cylindrical + top annulus + bottom annulus = 4 faces total
        face_count = result.faces().size()
        assert face_count == 4, f"Total faces: expected 4, got {face_count}"
    
        cyl_face_count = result.faces("%CYLINDER").size()
        assert cyl_face_count == 2, f"Cylindrical faces: expected 2 (outer+hole), got {cyl_face_count}"
    
        plane_face_count = result.faces("%PLANE").size()
        assert plane_face_count == 2, f"Planar faces: expected 2 (top+bottom), got {plane_face_count}"
    
        # Symmetry / centering check: COM should be at origin (model is concentric and centered)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL and abs(com.y) < TOL and abs(com.z) < TOL, (
            f"Center of mass: expected near (0,0,0), got ({com.x}, {com.y}, {com.z})"
        )
    
        # Check that a point within the hole is not inside the solid, while a point in the wall is inside
        # (Use a mid-height point)
        z_mid = 0.0  # cylinder is centered at origin by default
        assert not solid.isInside((0, 0, z_mid), tolerance=1e-7), (
            "Containment: expected center point to be outside (in through-hole), but it is inside"
        )
        assert solid.isInside((0.5 * (R + hole_r), 0, z_mid), tolerance=1e-7), (
            "Containment: expected point in annulus wall to be inside, but it is outside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00001490/gpt_generated.stl')
