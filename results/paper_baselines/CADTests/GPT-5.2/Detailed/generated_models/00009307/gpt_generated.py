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
        # Units are treated as mm in CadQuery; the prompt uses "units" but we keep the given numeric values.
    
        # --- Parameters ---
        table_L = 1.5
        table_W = 0.32143
        table_H = 0.064286
    
        leg_L = 0.064286
        leg_W = 0.32143
        leg_H = 0.47129
    
        # Each leg positioned ~1/3 of the table length from the respective ends:
        # left leg center x = -table_L/2 + table_L/3 = -table_L/6
        # right leg center x = +table_L/2 - table_L/3 = +table_L/6
        leg_x = table_L / 6.0
    
        # Place legs so their TOP is flush to the underside of tabletop.
        # Table is centered at Z=0 => underside at z = -table_H/2
        # Leg center z = underside - leg_H/2
        leg_center_z = (-table_H / 2.0) - (leg_H / 2.0)
    
        # --- Step 1: Tabletop ---
        tabletop = cq.Workplane("XY").box(table_L, table_W, table_H, centered=True)
    
        # --- Step 2: Two legs (as boxes), unioned to tabletop ---
        leg = cq.Workplane("XY").box(leg_L, leg_W, leg_H, centered=True)
    
        left_leg = leg.translate((-leg_x, 0, leg_center_z))
        right_leg = leg.translate((leg_x, 0, leg_center_z))
    
        result = tabletop.union(left_leg).union(right_leg)
    
        # --- Final object verification ---
        TOL = 1e-3
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents
        expected_x = table_L
        expected_y = table_W
        expected_z = table_H + leg_H  # legs extend downward from tabletop
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y length: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z length: expected {expected_z}, got {bb.zlen}"
    
        # Z placement: top of tabletop at +table_H/2, bottom of legs at -(table_H/2 + leg_H)
        assert abs(bb.zmax - (table_H / 2.0)) < TOL, f"Top Z: expected {table_H/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(table_H / 2.0 + leg_H))) < TOL, f"Bottom Z: expected {-(table_H/2.0 + leg_H)}, got {bb.zmin}"
    
        # Single solid after unions
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Desk is made of boxes only => all faces planar, no cylindrical faces
        n_faces = result.faces().size()
        n_plane = result.faces("%Plane").size()
        n_cyl = result.faces("%Cylinder").size()
        assert n_faces == n_plane, f"Planar faces: expected all faces planar ({n_faces}), got planar={n_plane}"
        assert n_cyl == 0, f"Cylindrical faces: expected 0, got {n_cyl}"
    
        # Volume check (three boxes, no overlap; legs touch tabletop at a face => union volume is additive)
        expected_vol = table_L * table_W * table_H + 2.0 * (leg_L * leg_W * leg_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Symmetry / centering: should be centered at X=0, Y=0; Z center is negative because legs hang down
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Leg position verification via inside tests:
        # Pick points within each leg near its center; should be inside.
        eps = 1e-4
        pt_left_leg = (-(leg_x), 0.0, leg_center_z)
        pt_right_leg = ((leg_x), 0.0, leg_center_z)
        assert solid.isInside(pt_left_leg, tolerance=1e-6), f"Containment: expected point inside left leg, got outside at {pt_left_leg}"
        assert solid.isInside(pt_right_leg, tolerance=1e-6), f"Containment: expected point inside right leg, got outside at {pt_right_leg}"
    
        # Point between legs under tabletop (in the gap region) should be empty:
        # Choose x=0 (between legs), z somewhere within leg height region but below tabletop underside.
        z_in_leg_region = (-table_H / 2.0) - (leg_H * 0.5)
        pt_gap = (0.0, 0.0, z_in_leg_region)
        assert not solid.isInside(pt_gap, tolerance=1e-6), f"Gap containment: expected point NOT inside (between legs), got inside at {pt_gap}"
    
        # Point within tabletop should be inside (ensures tabletop present across full length)
        pt_in_top = (0.0, 0.0, 0.0)
        assert solid.isInside(pt_in_top, tolerance=1e-6), f"Tabletop containment: expected point inside tabletop, got outside at {pt_in_top}"
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00009307/gpt_generated.stl')
