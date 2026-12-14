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
        # --- Parameters (units as given) ---
        outer_d = 1.5
        height = 0.113636
        hole_d = 0.738636
    
        outer_r = outer_d / 2.0
        hole_r = hole_d / 2.0
    
        # --- Step 1: Outer cylinder (disk) ---
        result = cq.Workplane("XY").circle(outer_r).extrude(height)
    
        # --- Step 2: Center through-hole ---
        result = result.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions (note: extrusion from XY goes from z=0..height)
        assert abs(bb.xlen - outer_d) < TOL, f"Overall X: expected {outer_d}, got {bb.xlen}"
        assert abs(bb.ylen - outer_d) < TOL, f"Overall Y: expected {outer_d}, got {bb.ylen}"
        assert abs(bb.zlen - height) < TOL, f"Overall Z: expected {height}, got {bb.zlen}"
        assert abs(bb.zmin - 0.0) < TOL, f"Z min: expected 0.0, got {bb.zmin}"
        assert abs(bb.zmax - height) < TOL, f"Z max: expected {height}, got {bb.zmax}"
    
        # Center of mass should be on central axis; z at mid-height due to symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected 0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected 0, got {com.y}"
        assert abs(com.z - height / 2.0) < TOL, f"COM Z: expected {height/2.0}, got {com.z}"
    
        # Face type counts: 2 planar annulus faces (top/bottom) + 2 cylindrical faces (OD + hole)
        cyl_faces = result.faces("%CYLINDER").size()
        plane_faces = result.faces("%PLANE").size()
        assert cyl_faces == 2, f"Cylindrical faces: expected 2 (OD + hole), got {cyl_faces}"
        assert plane_faces == 2, f"Planar faces: expected 2 (top + bottom), got {plane_faces}"
    
        # Volume check: (pi*R^2 - pi*r^2) * height
        expected_vol = math.pi * (outer_r**2 - hole_r**2) * height
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) < max(TOL, expected_vol * 1e-3), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Sanity: sample point inside material vs inside hole
        # - near outer ring should be inside
        assert solid.isInside((outer_r * 0.9, 0, height * 0.5), tolerance=1e-6), (
            "Containment: expected point in ring material to be inside, but it was outside"
        )
        # - along centerline should be void (hole), so point should be outside
        assert not solid.isInside((0, 0, height * 0.5), tolerance=1e-6), (
            "Containment: expected point on centerline (hole) to be outside, but it was inside"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00670817/gpt_generated.stl')
