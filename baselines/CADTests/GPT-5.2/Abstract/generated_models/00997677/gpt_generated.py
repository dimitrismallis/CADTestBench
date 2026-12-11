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
        plate_L = 120.0
        plate_W = 60.0
        plate_T = 4.0
    
        leg_L = 18.0
        leg_W = 30.0
        leg_H = 50.0
    
        end_margin = 12.0
    
        # Leg centers along X, symmetric about origin
        leg_center_x = (plate_L / 2.0) - end_margin - (leg_L / 2.0)
        leg_centers = [(-leg_center_x, 0.0), (leg_center_x, 0.0)]
    
        # --- Step 1: Tabletop plate (centered about Z=0) ---
        plate = cq.Workplane("XY").box(plate_L, plate_W, plate_T, centered=(True, True, True))
    
        # --- Step 2: Two legs as separate solids, starting at the bottom of the plate and extruding downward ---
        # Place sketch plane at z = -plate_T/2 (plate bottom), then extrude -leg_H.
        legs = (
            cq.Workplane("XY", origin=(0, 0, -plate_T / 2.0))
            .pushPoints(leg_centers)
            .rect(leg_L, leg_W)
            .extrude(-leg_H)
        )
    
        # --- Step 3: Union plate + legs ---
        result = plate.union(legs)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        exp_x = plate_L
        exp_y = plate_W
        exp_z = plate_T + leg_H
        assert abs(bb.xlen - exp_x) < TOL, f"Overall X length: expected {exp_x}, got {bb.xlen}"
        assert abs(bb.ylen - exp_y) < TOL, f"Overall Y length: expected {exp_y}, got {bb.ylen}"
        assert abs(bb.zlen - exp_z) < TOL, f"Overall Z length: expected {exp_z}, got {bb.zlen}"
    
        # Z placement
        assert abs(bb.zmax - (plate_T / 2.0)) < TOL, f"Top Z: expected {plate_T/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(plate_T / 2.0 + leg_H))) < TOL, f"Bottom Z: expected {- (plate_T/2.0 + leg_H)}, got {bb.zmin}"
    
        # Single solid
        assert result.solids().size() == 1, f"Solids count: expected 1, got {result.solids().size()}"
    
        # Only planar faces
        cyl_faces = result.faces("%Cylinder").size()
        assert cyl_faces == 0, f"Cylindrical faces: expected 0, got {cyl_faces}"
    
        # Planar face count: plate(6) + legs(12) - 2 internal mating faces = 16
        plane_faces = result.faces("%Plane").size()
        assert plane_faces == 16, f"Planar face count: expected 16, got {plane_faces}"
    
        # Symmetry in X and Y
        c = solid.Center()
        assert abs(c.x) < TOL, f"Center.X symmetry: expected ~0, got {c.x}"
        assert abs(c.y) < TOL, f"Center.Y symmetry: expected ~0, got {c.y}"
    
        # Legs existence at mid-leg height
        z_mid_leg = -plate_T / 2.0 - leg_H / 2.0
        for (x, y) in leg_centers:
            inside = solid.isInside((x, y, z_mid_leg), tolerance=1e-6)
            assert inside, f"Leg presence: expected inside at leg center ({x},{y},{z_mid_leg}), got isInside={inside}"
    
        # Space between legs should be empty at mid-leg height
        mid_between_inside = solid.isInside((0.0, 0.0, z_mid_leg), tolerance=1e-6)
        assert not mid_between_inside, (
            f"Between-legs void: expected isInside=False at (0,0,{z_mid_leg}), got {mid_between_inside}"
        )
    
        # Volume: plate + 2 legs
        exp_vol = (plate_L * plate_W * plate_T) + 2.0 * (leg_L * leg_W * leg_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - exp_vol) / exp_vol < 1e-6, (
            f"Volume: expected {exp_vol}, got {actual_vol}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00997677/gpt_generated.stl')
