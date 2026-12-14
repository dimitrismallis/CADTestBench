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
        cyl_radius = 20.0
        cyl_height = 30.0
    
        # Regular octagon "diameter" as used by cq.polygon(nSides, diameter):
        # This is the diameter of the circumscribed circle (distance across vertices).
        oct_diam = 16.0  # must be < 2*cyl_radius to fit
        n_sides = 8
    
        # --- Step 1: Cylinder (circle sketch extruded) ---
        result = cq.Workplane("XY").circle(cyl_radius).extrude(cyl_height)
    
        # --- Step 2: Octagonal through-hole (polygon sketch negatively extruded / cut) ---
        # Create the octagon on the top face and cut through all.
        result = (
            result
            .faces(">Z").workplane(centerOption="CenterOfMass")
            .polygon(n_sides, oct_diam)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions (should remain those of the cylinder)
        exp_xlen = 2 * cyl_radius
        exp_ylen = 2 * cyl_radius
        exp_zlen = cyl_height
        assert abs(bb.xlen - exp_xlen) < TOL, f"Overall X length: expected {exp_xlen}, got {bb.xlen}"
        assert abs(bb.ylen - exp_ylen) < TOL, f"Overall Y length: expected {exp_ylen}, got {bb.ylen}"
        assert abs(bb.zlen - exp_zlen) < TOL, f"Overall Z length: expected {exp_zlen}, got {bb.zlen}"
    
        # Solid should be centered in X/Y; Z should run from 0..height (because extrude from XY goes +Z)
        assert abs(bb.xmin + cyl_radius) < TOL and abs(bb.xmax - cyl_radius) < TOL, (
            f"X extents: expected [{-cyl_radius},{cyl_radius}], got [{bb.xmin},{bb.xmax}]"
        )
        assert abs(bb.ymin + cyl_radius) < TOL and abs(bb.ymax - cyl_radius) < TOL, (
            f"Y extents: expected [{-cyl_radius},{cyl_radius}], got [{bb.ymin},{bb.ymax}]"
        )
        assert abs(bb.zmin - 0.0) < TOL and abs(bb.zmax - cyl_height) < TOL, (
            f"Z extents: expected [0,{cyl_height}], got [{bb.zmin},{bb.zmax}]"
        )
    
        # Face type counts:
        # - Outer cylinder contributes 1 cylindrical face
        # - Octagonal hole contributes 8 planar side faces (not cylindrical)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 1, f"Cylindrical faces: expected 1 (outer wall), got {cyl_faces}"
    
        # Planar faces: top and bottom annular faces (2) + 8 planar faces for the octagon hole walls = 10
        # (No other planar faces expected in this simple model.)
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 10, f"Planar faces: expected 10 (2 caps + 8 hole walls), got {plane_faces}"
    
        # Volume check: cylinder volume minus regular octagonal prism volume
        V_cyl = math.pi * (cyl_radius ** 2) * cyl_height
    
        # Regular octagon area from circumradius R = oct_diam/2:
        # A = (n/2) * R^2 * sin(2*pi/n)
        R = oct_diam / 2.0
        A_oct = (n_sides / 2.0) * (R ** 2) * math.sin(2.0 * math.pi / n_sides)
        V_hole = A_oct * cyl_height
        V_expected = V_cyl - V_hole
        V_actual = solid.Volume()
        rel_err = abs(V_actual - V_expected) / V_expected
        assert rel_err < 0.01, f"Volume: expected {V_expected:.3f}, got {V_actual:.3f} (rel err {rel_err:.4f})"
    
        # Centerline should be void (hole exists through entire height)
        # Points along the central axis should be outside the solid due to the through-hole.
        for z in (cyl_height * 0.1, cyl_height * 0.5, cyl_height * 0.9):
            inside = solid.isInside((0, 0, z), tolerance=1e-6)
            assert inside is False, f"Center point at z={z:.2f} should be in the hole (outside solid), got inside={inside}"
    
        # A point in the material away from the hole should be inside.
        # Pick point on +X axis that is inside cylinder but outside octagon: near outer radius.
        test_pt = (cyl_radius * 0.9, 0, cyl_height * 0.5)
        inside_mat = solid.isInside(test_pt, tolerance=1e-6)
        assert inside_mat is True, f"Material point {test_pt} should be inside solid, got inside={inside_mat}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997536/gpt_generated.stl')
