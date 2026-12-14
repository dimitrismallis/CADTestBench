import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import math
    import cadquery as cq
    
    
    def _bb_str(bb):
        return (
            f"xlen={bb.xlen:.6f}, ylen={bb.ylen:.6f}, zlen={bb.zlen:.6f} "
            f"(xmin={bb.xmin:.6f}, xmax={bb.xmax:.6f}, "
            f"ymin={bb.ymin:.6f}, ymax={bb.ymax:.6f}, "
            f"zmin={bb.zmin:.6f}, zmax={bb.zmax:.6f})"
        )
    
    
    def create_cad() -> cq.Workplane:
        # Units: treat given "units" as mm-equivalents in CadQuery.
        # --- Parameters ---
        table_L = 1.5
        table_W = 0.32143
        table_H = 0.064286  # tabletop thickness
    
        leg_L = 0.064286    # leg thickness along X
        leg_W = 0.32143     # matches table width
        leg_H = 0.47129     # leg height in Z
    
        # Leg placement: "approximately 1/3 of the table's length from the respective ends"
        # If tabletop spans [-L/2, +L/2], then:
        # left end = -L/2; point 1/3 inwards: -L/2 + L/3 = -L/6
        # right end = +L/2 - L/3 = +L/6
        leg_center_x_left = -table_L / 6.0
        leg_center_x_right = +table_L / 6.0
    
        # Z placement: put tabletop centered at z=0, so underside at -table_H/2.
        # Place legs under it so leg top meets underside:
        # leg center z = underside_z - leg_H/2
        tabletop_center_z = 0.0
        tabletop_underside_z = tabletop_center_z - table_H / 2.0
        leg_center_z = tabletop_underside_z - leg_H / 2.0
    
        # --- Step 1: Tabletop ---
        table = cq.Workplane("XY").box(table_L, table_W, table_H, centered=True)
    
        # --- Debug: Step 1 ---
        bb = table.val().BoundingBox()
        exp_vol = table_L * table_W * table_H
        print("[Step 1 - Tabletop] BB:", _bb_str(bb))
        print(f"[Step 1 - Tabletop] Expected dims: LxWxH = {table_L} x {table_W} x {table_H}")
        print(f"[Step 1 - Tabletop] Volume: {table.val().Volume():.9f}, expected {exp_vol:.9f}")
        print(f"[Step 1 - Tabletop] Faces: {table.faces().size()} (expected 6)")
        ok = (abs(bb.xlen - table_L) < 1e-6 and abs(bb.ylen - table_W) < 1e-6 and abs(bb.zlen - table_H) < 1e-6)
        print(f"[Step 1 - Tabletop] {'PASS' if ok else 'MISMATCH: tabletop dimensions'}")
    
        # --- Step 2: Left leg (create + place) ---
        left_leg = (
            cq.Workplane("XY")
            .box(leg_L, leg_W, leg_H, centered=True)
            .translate((leg_center_x_left, 0.0, leg_center_z))
        )
        combined_2 = table.union(left_leg)
    
        # --- Debug: Step 2 ---
        bb_leg = left_leg.val().BoundingBox()
        bb2 = combined_2.val().BoundingBox()
        exp_leg_vol = leg_L * leg_W * leg_H
        exp_comb_vol = exp_vol + exp_leg_vol
        print("[Step 2 - Left leg] Left leg BB:", _bb_str(bb_leg))
        print(f"[Step 2 - Left leg] Expected leg dims: {leg_L} x {leg_W} x {leg_H}")
        print(f"[Step 2 - Left leg] Left leg center (expected x={leg_center_x_left}, z={leg_center_z}): {left_leg.val().Center()}")
        print("[Step 2 - Union tabletop+left] Combined BB:", _bb_str(bb2))
        print(f"[Step 2 - Union tabletop+left] Volume: {combined_2.val().Volume():.9f}, expected ~{exp_comb_vol:.9f}")
        print(f"[Step 2 - Union tabletop+left] Solids: {combined_2.solids().size()} (expected 1)")
        ok2 = combined_2.solids().size() == 1
        print(f"[Step 2 - Union tabletop+left] {'PASS' if ok2 else 'MISMATCH: union did not produce one solid'}")
    
        # --- Step 3: Right leg (create + place) and final union ---
        right_leg = (
            cq.Workplane("XY")
            .box(leg_L, leg_W, leg_H, centered=True)
            .translate((leg_center_x_right, 0.0, leg_center_z))
        )
        result = combined_2.union(right_leg)
    
        # --- Debug: Step 3 ---
        bb_rleg = right_leg.val().BoundingBox()
        bb3 = result.val().BoundingBox()
        exp_total_vol = exp_vol + 2 * exp_leg_vol
        print("[Step 3 - Right leg] Right leg BB:", _bb_str(bb_rleg))
        print(f"[Step 3 - Right leg] Right leg center (expected x={leg_center_x_right}, z={leg_center_z}): {right_leg.val().Center()}")
        print("[Step 3 - Final union] Final BB:", _bb_str(bb3))
        print(f"[Step 3 - Final union] Volume: {result.val().Volume():.9f}, expected ~{exp_total_vol:.9f}")
        print(f"[Step 3 - Final union] Faces: {result.faces().size()} (info)")
        print(f"[Step 3 - Final union] Solids: {result.solids().size()} (expected 1)")
        ok3 = (result.solids().size() == 1 and abs(bb3.ylen - table_W) < 1e-6)
        print(f"[Step 3 - Final union] {'PASS' if ok3 else 'MISMATCH: final solid or width'}")
    
        # --- Final object verification ---
        TOL = 1e-6
    
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall extents:
        # X should remain table length (legs are inside length), Y should match table width,
        # Z should be table_H + leg_H (table centered at 0, legs under it).
        expected_x = table_L
        expected_y = table_W
        expected_z = table_H + leg_H
    
        assert abs(bb.xlen - expected_x) < TOL, f"Overall X length expected {expected_x}, got {bb.xlen}"
        assert abs(bb.ylen - expected_y) < TOL, f"Overall Y width expected {expected_y}, got {bb.ylen}"
        assert abs(bb.zlen - expected_z) < TOL, f"Overall Z height expected {expected_z}, got {bb.zlen}"
    
        # Z positioning: top of tabletop at +table_H/2, bottom at -(table_H/2 + leg_H)
        assert abs(bb.zmax - (table_H / 2.0)) < TOL, f"Top Z expected {table_H/2.0}, got {bb.zmax}"
        assert abs(bb.zmin - (-(table_H / 2.0 + leg_H))) < TOL, f"Bottom Z expected {-(table_H/2.0 + leg_H)}, got {bb.zmin}"
    
        # Solid count
        assert result.solids().size() == 1, f"Expected 1 solid, got {result.solids().size()}"
    
        # Volume check (union should be additive; legs do not overlap tabletop except touching at face)
        expected_total_vol = expected_x * expected_y * table_H + 2.0 * (leg_L * leg_W * leg_H)
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_total_vol) / expected_total_vol < 1e-6, (
            f"Volume expected {expected_total_vol}, got {actual_vol}"
        )
    
        # Symmetry / centering checks
        com = cq.Shape.centerOfMass(solid)
        assert abs(com.y) < 1e-9, f"Center of mass Y expected 0 (symmetric), got {com.y}"
    
        # Legs placement approx at +/- L/6 in X: COM in X should be 0 due to symmetric legs + centered top
        assert abs(com.x) < 1e-9, f"Center of mass X expected 0 (symmetric legs), got {com.x}"
    
        return result
    
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_detailed_22/generation_20260226_181709/generated_models/00009307/gpt_generated.stl')
