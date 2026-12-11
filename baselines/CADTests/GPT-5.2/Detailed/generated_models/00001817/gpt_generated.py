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
        top_L = 1.20302
        top_W = 0.55872
        top_H = 0.020134
    
        leg_S = 0.060403  # square side
        leg_H = 0.75
    
        # --- Step 1: Table top (centered on origin) ---
        top = cq.Workplane("XY").box(top_L, top_W, top_H, centered=True)
    
        # --- Step 2: Four legs as separate solid, then union to top ---
        # Leg centers so outer faces align with tabletop outer edges.
        x_off = top_L / 2 - leg_S / 2
        y_off = top_W / 2 - leg_S / 2
        leg_pts = [( x_off,  y_off),
                   ( x_off, -y_off),
                   (-x_off,  y_off),
                   (-x_off, -y_off)]
    
        # Place legs so their TOP faces touch the bottom face of tabletop (z = -top_H/2)
        legs = (
            cq.Workplane("XY", origin=(0, 0, -top_H / 2))
            .pushPoints(leg_pts)
            .rect(leg_S, leg_S)
            .extrude(-leg_H, combine=False)
        )
    
        result = top.union(legs)
    
        # --- Final object verification ---
        TOL = 1e-3  # small absolute tolerance (dimensions are ~1 unit)
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = top_L
        expected_y = top_W
        expected_z = top_H + leg_H
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z: expected {expected_z}, got {bb.zlen}"
    
        expected_zmax = top_H / 2
        expected_zmin = -top_H / 2 - leg_H
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
    
        # Should be a single solid (unioned tabletop + legs)
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # All faces should be planar (no cylinders expected)
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
        plane_faces = result.faces("%Plane").size()
        assert plane_faces > 0, f"Planar faces: expected >0, got {plane_faces}"
    
        # Volume check: top + 4 legs
        expected_vol = (top_L * top_W * top_H) + 4.0 * (leg_S * leg_S * leg_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-3, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Center of mass should lie on X=0,Y=0 by symmetry
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"COM X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"COM Y: expected ~0, got {com.y}"
    
        # Containment tests: points inside each leg and inside tabletop; and a point outside the model
        z_in_leg = expected_zmin + 0.1 * leg_H
        for (px, py) in leg_pts:
            assert solid.isInside((px, py, z_in_leg), tolerance=1e-6), (
                f"Inside check: expected point inside leg at ({px},{py},{z_in_leg})"
            )
    
        # Inside tabletop away from legs
        assert solid.isInside((0, 0, 0), tolerance=1e-6), "Inside check: expected origin inside tabletop"
    
        # Outside point (beyond +X extent)
        assert not solid.isInside((bb.xmax + 0.01, 0, 0), tolerance=1e-6), (
            "Outside check: expected point outside model"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00001817/gpt_generated.stl')
