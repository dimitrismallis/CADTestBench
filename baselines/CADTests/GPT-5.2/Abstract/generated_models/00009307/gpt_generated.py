import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def create_cad() -> cq.Workplane:
        # --- Parameters (mm) ---
        table_len = 900.0   # X
        table_wid = 500.0   # Y
        table_thk = 30.0    # Z (also leg extrusion thickness per prompt)
    
        # Legs: "length" ~ 1/3 of table length (interpreted as vertical drop in -Z)
        leg_height = table_len / 3.0  # along Z, downward from tabletop bottom
    
        # Leg footprint (in XY)
        leg_x = 80.0
        leg_y = 80.0
    
        # --- Step 1: Tabletop surface (a slab) ---
        # Centered at origin: Z goes from -table_thk/2 to +table_thk/2
        tabletop = cq.Workplane("XY").box(table_len, table_wid, table_thk, centered=True)
    
        # --- Step 2: Left leg, attached to left side, under tabletop ---
        # Leg is also a box, thickness in Z is "leg_height" (vertical).
        # Place its top face flush to tabletop bottom, and its outer face flush to left side of tabletop.
        left_leg_center = (
            -table_len / 2.0 + leg_x / 2.0,  # flush to left side
            0.0,                             # centered in Y for simplicity
            -table_thk / 2.0 - leg_height / 2.0  # top of leg at tabletop bottom
        )
        left_leg = (
            cq.Workplane("XY")
            .workplane(offset=left_leg_center[2])
            .center(left_leg_center[0], left_leg_center[1])
            .box(leg_x, leg_y, leg_height, centered=True)
        )
    
        # --- Step 3: Right leg, attached to right side, under tabletop (symmetric) ---
        right_leg_center = (
            +table_len / 2.0 - leg_x / 2.0,
            0.0,
            left_leg_center[2]
        )
        right_leg = (
            cq.Workplane("XY")
            .workplane(offset=right_leg_center[2])
            .center(right_leg_center[0], right_leg_center[1])
            .box(leg_x, leg_y, leg_height, centered=True)
        )
    
        result = tabletop.union(left_leg).union(right_leg)
    
        # --- Final object verification ---
        TOL = 1e-2
        solid = result.val()
        bb = solid.BoundingBox()
    
        expected_x = table_len
        expected_y = table_wid
        expected_z = table_thk + leg_height  # top of tabletop to bottom of legs
    
        assert abs(bb.xlen - expected_x) < TOL, f"X size: expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Y size: expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Z size: expected {expected_z}, got {bb.zlen}"
    
        # Check the top and bottom Z positions
        assert abs(bb.zmax - (table_thk / 2.0)) < TOL, f"Top Z: expected {table_thk/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(table_thk / 2.0 + leg_height))) < TOL, (
            f"Bottom Z: expected {-(table_thk/2.0 + leg_height)}, got {bb.zmin}"
        )
    
        # Single fused solid
        assert result.solids().size() == 1, f"Solids: expected 1, got {result.solids().size()}"
    
        # Symmetry about YZ plane (X=0): COM x should be ~0 (legs symmetric)
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.x) < TOL, f"Center of mass X: expected ~0, got {com.x}"
        assert abs(com.y) < TOL, f"Center of mass Y: expected ~0, got {com.y}"
    
        # Volume check: tabletop + 2 legs (no overlap, only touching at a face)
        expected_vol = (table_len * table_wid * table_thk) + 2.0 * (leg_x * leg_y * leg_height)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Feature sanity: there should be vertical planar side faces (>0 count) and no cylindrical faces.
        assert result.faces("%CYLINDER").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%CYLINDER').size()}"
        )
        assert result.faces("%PLANE").size() >= 6, (
            f"Planar faces: expected >=6, got {result.faces('%PLANE').size()}"
        )
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_abstract_2/generation_20260227_130644/generated_models/00009307/gpt_generated.stl')
