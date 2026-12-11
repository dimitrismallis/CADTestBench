import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Parameters (mm)
        table_len = 120.0   # X
        table_wid = 80.0    # Y
        top_thk   = 6.0     # tabletop thickness
    
        leg_side  = 10.0    # square leg cross-section
        leg_h     = 90.0    # leg length downward from underside
    
        # Leg centers inset from tabletop edges by half the leg width
        inset_x = leg_side / 2.0
        inset_y = leg_side / 2.0
        leg_center_rect_x = table_len - 2.0 * inset_x
        leg_center_rect_y = table_wid - 2.0 * inset_y
    
        # --- Step 1: Tabletop ---
        result = cq.Workplane("XY").box(table_len, table_wid, top_thk, centered=True)
    
        # --- Debug: Step 1 ---
        solid1 = result.val()
        bb1 = solid1.BoundingBox()
        expected_vol1 = table_len * table_wid * top_thk
        print("[Step 1 - Tabletop] BoundingBox "
              f"x={bb1.xlen:.2f}, y={bb1.ylen:.2f}, z={bb1.zlen:.2f} "
              f"(expected: {table_len:.2f}, {table_wid:.2f}, {top_thk:.2f})")
        print(f"[Step 1 - Tabletop] zmin={bb1.zmin:.2f}, zmax={bb1.zmax:.2f} (expected: {-top_thk/2.0:.2f}, {top_thk/2.0:.2f})")
        print(f"[Step 1 - Tabletop] Volume={solid1.Volume():.2f} (expected: {expected_vol1:.2f})")
        print(f"[Step 1 - Tabletop] Faces={result.faces().size()} (expected: 6)")
        print("[Step 1 - Tabletop] " +
              ("PASS" if (abs(bb1.xlen-table_len) < 1e-6 and abs(bb1.ylen-table_wid) < 1e-6 and abs(bb1.zlen-top_thk) < 1e-6)
               else "MISMATCH: tabletop dimensions"))
    
        # --- Step 2: Legs ---
        # NOTE: bottom face workplane has normal along -Z, so extrude(+leg_h) goes downward in global coords.
        result = (
            result
            .faces("<Z")
            .workplane(centerOption="CenterOfMass")
            .rect(leg_center_rect_x, leg_center_rect_y, forConstruction=True)
            .vertices()
            .rect(leg_side, leg_side)
            .extrude(leg_h, combine=True)
        )
    
        # --- Debug: Step 2 ---
        solid2 = result.val()
        bb2 = solid2.BoundingBox()
        expected_zlen = top_thk + leg_h
        expected_zmax = top_thk / 2.0
        expected_zmin = -(top_thk / 2.0 + leg_h)
        expected_vol2 = expected_vol1 + 4.0 * (leg_side * leg_side * leg_h)
    
        print("[Step 2 - Legs added] BoundingBox "
              f"x={bb2.xlen:.2f}, y={bb2.ylen:.2f}, z={bb2.zlen:.2f} "
              f"(expected: {table_len:.2f}, {table_wid:.2f}, {expected_zlen:.2f})")
        print(f"[Step 2 - Legs added] zmin={bb2.zmin:.2f}, zmax={bb2.zmax:.2f} "
              f"(expected zmin={expected_zmin:.2f}, zmax={expected_zmax:.2f})")
        print(f"[Step 2 - Legs added] Volume={solid2.Volume():.2f} (expected: {expected_vol2:.2f})")
        print(f"[Step 2 - Legs added] Solids count={result.solids().size()} (expected: 1)")
        print(f"[Step 2 - Legs added] Cylindrical faces={result.faces('%Cylinder').size()} (expected: 0)")
        print("[Step 2 - Legs added] " +
              ("PASS" if (abs(bb2.xlen-table_len) < 1e-6 and abs(bb2.ylen-table_wid) < 1e-6 and abs(bb2.zlen-expected_zlen) < 1e-6)
               else "MISMATCH: overall dimensions after legs"))
    
        # --- Final object verification ---
        TOL = 1e-6
        solid = result.val()
        bb = solid.BoundingBox()
    
        # Overall dims
        assert abs(bb.xlen - table_len) < TOL, f"X length: expected {table_len}, got {bb.xlen}"
        assert abs(bb.ylen - table_wid) < TOL, f"Y width: expected {table_wid}, got {bb.ylen}"
        assert abs(bb.zlen - expected_zlen) < TOL, f"Z height: expected {expected_zlen}, got {bb.zlen}"
    
        # Z extents (top stays at +top_thk/2, legs go down)
        assert abs(bb.zmax - expected_zmax) < TOL, f"Z max: expected {expected_zmax}, got {bb.zmax}"
        assert abs(bb.zmin - expected_zmin) < TOL, f"Z min: expected {expected_zmin}, got {bb.zmin}"
    
        # One fused solid
        assert result.solids().size() == 1, f"Solids: expected 1 fused solid, got {result.solids().size()}"
    
        # Volume
        expected_vol = expected_vol2
        actual_vol = solid.Volume()
        assert abs(actual_vol - expected_vol) / expected_vol < 1e-6, (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Sanity: no cylindrical faces expected
        assert result.faces("%Cylinder").size() == 0, (
            f"Cylindrical faces: expected 0, got {result.faces('%Cylinder').size()}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt_print_abstract_22/generation_20260226_181757/generated_models/00001817/gpt_generated.stl')
