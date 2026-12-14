import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        table_L = 900.0   # length along X
        table_W = 500.0   # width along Y
        table_T = 30.0    # thickness along Z (table "extrusion amount")
    
        # Legs: height approximately 1/3 of table length
        leg_H = table_L / 3.0          # vertical height along Z
        leg_W = 120.0                  # along Y
        leg_T = table_T                # along X (leg "extruded by same amount as table")
        inset_x = 40.0                 # move legs slightly inward from table ends
    
        # --- Step 1: Tabletop ---
        # Centered at origin; spans Z from -T/2 to +T/2
        tabletop = cq.Workplane("XY").box(table_L, table_W, table_T, centered=True)
    
        # --- Debug: Step 1 ---
        bb1 = tabletop.val().BoundingBox()
        vol1 = tabletop.val().Volume()
        print(f"[Step 1 - Tabletop] BoundingBox (LxWxT): {bb1.xlen:.2f} x {bb1.ylen:.2f} x {bb1.zlen:.2f}")
        print(f"[Step 1 - Tabletop] Expected: {table_L:.2f} x {table_W:.2f} x {table_T:.2f}")
        print(f"[Step 1 - Tabletop] Volume: {vol1:.2f} (expected {table_L*table_W*table_T:.2f})")
        print(f"[Step 1 - Tabletop] Faces: {tabletop.faces().size()} (expected 6)")
        print(f"[Step 1 - Tabletop] {'PASS' if abs(bb1.xlen-table_L)<1e-6 and abs(bb1.ylen-table_W)<1e-6 and abs(bb1.zlen-table_T)<1e-6 else 'MISMATCH: tabletop dims'}")
    
        # Helper: compute Z center of leg so it touches underside of tabletop
        # Table bottom at z = -table_T/2. Leg top should be at -table_T/2.
        # Leg extends +/- leg_H/2 about its center => center_z = bottom_z - leg_H/2
        leg_center_z = (-table_T / 2.0) - (leg_H / 2.0)
    
        # --- Step 2: Left leg (near -X side), union to tabletop ---
        left_x = -(table_L / 2.0) + inset_x + (leg_T / 2.0)
        left_leg = (
            cq.Workplane("XY")
            .box(leg_T, leg_W, leg_H, centered=True)
            .translate((left_x, 0.0, leg_center_z))
        )
        desk = tabletop.union(left_leg)
    
        # --- Debug: Step 2 ---
        bb2 = desk.val().BoundingBox()
        vol2 = desk.val().Volume()
        expected_vol2 = table_L * table_W * table_T + leg_T * leg_W * leg_H
        print(f"[Step 2 - Left leg union] Desk BoundingBox: {bb2.xlen:.2f} x {bb2.ylen:.2f} x {bb2.zlen:.2f}")
        print(f"[Step 2 - Left leg union] Volume: {vol2:.2f} (expected {expected_vol2:.2f})")
        print(f"[Step 2 - Left leg union] Solids in selection: {desk.solids().size()} (expected 1 after union)")
        print(f"[Step 2 - Left leg union] Cylindrical faces: {desk.faces('%Cylinder').size()} (expected 0)")
        print(f"[Step 2 - Left leg union] {'PASS' if desk.solids().size()==1 and abs(vol2-expected_vol2)/expected_vol2<1e-6 else 'MISMATCH: union/volume'}")
    
        # --- Step 3: Right leg (near +X side), union to desk ---
        right_x = (table_L / 2.0) - inset_x - (leg_T / 2.0)
        right_leg = (
            cq.Workplane("XY")
            .box(leg_T, leg_W, leg_H, centered=True)
            .translate((right_x, 0.0, leg_center_z))
        )
        desk = desk.union(right_leg)
    
        # --- Debug: Step 3 ---
        bb3 = desk.val().BoundingBox()
        vol3 = desk.val().Volume()
        expected_vol3 = table_L * table_W * table_T + 2.0 * (leg_T * leg_W * leg_H)
        print(f"[Step 3 - Right leg union] Desk BoundingBox: {bb3.xlen:.2f} x {bb3.ylen:.2f} x {bb3.zlen:.2f}")
        print(f"[Step 3 - Right leg union] Expected approx X: {table_L:.2f} (legs shouldn't extend past tabletop)")
        print(f"[Step 3 - Right leg union] Volume: {vol3:.2f} (expected {expected_vol3:.2f})")
        print(f"[Step 3 - Right leg union] Faces: {desk.faces().size()} (info)")
        print(f"[Step 3 - Right leg union] Solids in selection: {desk.solids().size()} (expected 1)")
        print(f"[Step 3 - Right leg union] {'PASS' if desk.solids().size()==1 and abs(bb3.xlen-table_L)<1e-6 else 'MISMATCH: overall length or union'}")
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = desk.val()
        bb = solid.BoundingBox()
    
        # Overall dimensions
        assert abs(bb.xlen - table_L) < TOL, f"Overall X length: expected {table_L}, got {bb.xlen}"
        assert abs(bb.ylen - table_W) < TOL, f"Overall Y width: expected {table_W}, got {bb.ylen}"
        assert abs(bb.zlen - (table_T + leg_H)) < TOL, (
            f"Overall Z height: expected tabletop thickness + leg height = {table_T + leg_H}, got {bb.zlen}"
        )
    
        # One solid after unions
        assert desk.solids().size() == 1, f"Expected 1 fused solid, got {desk.solids().size()}"
    
        # No cylindrical faces expected in this simple boxy desk
        assert desk.faces("%Cylinder").size() == 0, f"Expected 0 cylindrical faces, got {desk.faces('%Cylinder').size()}"
    
        # Volume check
        expected_vol = table_L * table_W * table_T + 2.0 * (leg_T * leg_W * leg_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Check legs are on left and right (material exists below tabletop near both ends)
        # Points chosen inside each leg volume (slightly inward, slightly below tabletop bottom).
        z_probe = (-table_T / 2.0) - 10.0
        left_probe = (left_x, 0.0, z_probe)
        right_probe = (right_x, 0.0, z_probe)
        assert solid.isInside(left_probe, tolerance=1e-6), f"Expected left leg material at {left_probe}, but point is not inside solid"
        assert solid.isInside(right_probe, tolerance=1e-6), f"Expected right leg material at {right_probe}, but point is not inside solid"
    
        # Check underside contact: point exactly at interface should be on boundary; use a slightly-inside point above leg top and slightly-inside leg
        # Above leg top means z just above -T/2, and x at leg center.
        assert solid.isInside((left_x, 0.0, (-table_T/2.0) - 1e-3), tolerance=1e-6), "Left leg should extend up to underside of tabletop"
        assert solid.isInside((right_x, 0.0, (-table_T/2.0) - 1e-3), tolerance=1e-6), "Right leg should extend up to underside of tabletop"
    
        return desk
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00009307/gpt_generated.stl')
