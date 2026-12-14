import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # --- Parameters ---
        outer_r = 20.0
        inner_r = 12.0
        length_y = 30.0  # extrusion length along Y (ring axis = Y)
    
        assert inner_r > 0 and outer_r > inner_r and length_y > 0
    
        # --- Step 1-3: Ring (annulus) sketch on XZ plane, extruded along Y (both directions to center) ---
        result = (
            cq.Workplane("XZ")
            .circle(outer_r)
            .circle(inner_r)
            .extrude(length_y / 2.0, both=True)  # total thickness = length_y, centered about XZ plane
        )
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions: diameter in X and Z, extrusion length in Y
        exp_x = 2 * outer_r
        exp_y = length_y
        exp_z = 2 * outer_r
        assert abs(bb.xlen - exp_x) < TOL, f"X size: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Y size: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Z size: expected {exp_z}, got {bb.zlen}"
    
        # Symmetry about origin
        c = solid.Center()
        assert abs(c.x) < TOL and abs(c.y) < TOL and abs(c.z) < TOL, (
            f"Center: expected ~(0,0,0), got ({c.x},{c.y},{c.z})"
        )
    
        # Volume check: area(annulus) * length_y
        exp_vol = math.pi * (outer_r**2 - inner_r**2) * length_y
        got_vol = solid.Volume()
        rel_err = abs(got_vol - exp_vol) / exp_vol
        assert rel_err < 0.01, f"Volume: expected {exp_vol:.3f}, got {got_vol:.3f} (rel err {rel_err:.4f})"
    
        # Cylindrical faces: commonly 4 when using both=True (split into two per cylinder)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 4, f"Cylindrical faces: expected 4 (inner+outer, split), got {cyl_faces}"
    
        # Two planar end faces (perpendicular to Y)
        end_faces = result.faces("#Y").size()
        assert end_faces == 2, f"End faces (#Y): expected 2, got {end_faces}"
    
        # Verify the hole exists and ring thickness matches by point containment tests at y=0 mid-plane.
        # Inside the bore should be OUTSIDE the solid:
        assert not solid.isInside((0.0, 0.0, 0.0), tolerance=1e-6), (
            "Bore check: expected origin to be inside the hole (outside solid), but it is inside solid"
        )
    
        # A point between inner and outer radius should be INSIDE the solid:
        mid_r = (inner_r + outer_r) / 2.0
        assert solid.isInside((mid_r, 0.0, 0.0), tolerance=1e-6), (
            f"Material check: expected point at r={(mid_r):.3f} to be inside solid, but it is not"
        )
    
        # A point outside the outer radius should be OUTSIDE the solid:
        assert not solid.isInside((outer_r + 1.0, 0.0, 0.0), tolerance=1e-6), (
            "Outside check: expected point outside outer radius to be outside solid, but it is inside"
        )
    
        # Single solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00670279/gpt_generated.stl')
