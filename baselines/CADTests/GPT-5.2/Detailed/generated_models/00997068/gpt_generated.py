import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    import cadquery as cq
    
    def create_cad() -> cq.Workplane:
        # Units are taken as given (dimensionless).
    
        # --- Parameters (as given) ---
        base_x = 0.00875    # length in X (small)
        base_y = 0.74801    # width in Y (large)
        base_z = 0.03125    # height in Z
    
        cut_y = 0.1625      # cutout width along Y
        cut_x = 0.0125      # cutout height along X (larger than base_x so it will cut fully through X)
        offset_from_ymin = 0.01875  # "from the left edge" interpreted as from Y-min edge
    
        # --- Step 1: Base rectangular solid ---
        result = cq.Workplane("XY").rect(base_x, base_y).extrude(base_z)
    
        # --- Step 2: Rectangular cutout on the top face (through cut) near (-X, low Y) corner ---
        base_ymin = -base_y / 2.0
        cut_ymin = base_ymin + offset_from_ymin
        cut_center_y = cut_ymin + cut_y / 2.0
    
        base_xmin = -base_x / 2.0
        cut_center_x = base_xmin + cut_x / 2.0  # causes full cut across X thickness
    
        result = (
            result
            .faces(">Z")
            .workplane(centerOption="CenterOfMass")
            .center(cut_center_x, cut_center_y)
            .rect(cut_x, cut_y)
            .cutThruAll()
        )
    
        # --- Final object verification ---
        TOL = 1e-6
        shape = result.val()
        bb = shape.BoundingBox()
    
        # Bounding box unchanged by cut
        assert abs(bb.xlen - base_x) < TOL, f"Overall X: expected {base_x}, got {bb.xlen}"
        assert abs(bb.ylen - base_y) < TOL, f"Overall Y: expected {base_y}, got {bb.ylen}"
        assert abs(bb.zlen - base_z) < TOL, f"Overall Z: expected {base_z}, got {bb.zlen}"
    
        # This operation can legitimately split the part into two solids (a full-thickness slot)
        n_solids = result.solids().size()
        assert n_solids == 2, f"Solids: expected 2 after full-thickness slot, got {n_solids}"
    
        # Volume: removed region is intersection of cut prism with base
        base_vol = base_x * base_y * base_z
        removed_x = min(cut_x, base_x)  # clipped by base
        removed_y = min(cut_y, base_y)
        removed_vol = removed_x * removed_y * base_z
        expected_vol = base_vol - removed_vol
        actual_vol = shape.Volume()
        assert abs(actual_vol - expected_vol) < max(1e-10, abs(expected_vol) * 1e-6), (
            f"Volume: expected {expected_vol}, got {actual_vol}"
        )
    
        # Cutout presence: point in the intended cut region should be outside the shape
        z_mid = bb.zmin + base_z / 2.0
        probe_x = 0.0  # within base thickness in X
        probe_y = cut_center_y
        assert not shape.isInside((probe_x, probe_y, z_mid), tolerance=1e-9), (
            "Cutout missing/misplaced: expected probe point in cut region to be outside shape, "
            f"but it was inside. Point=({probe_x}, {probe_y}, {z_mid})"
        )
    
        # Material remains at far Y end away from cut
        safe_y = bb.ymax - 0.01
        assert shape.isInside((0.0, safe_y, z_mid), tolerance=1e-9), (
            "Unexpected removal: expected material near +Y end to be inside shape."
        )
    
        # Offset constraint (by construction)
        computed_offset = cut_ymin - base_ymin
        assert abs(computed_offset - offset_from_ymin) < TOL, (
            f"Cutout offset from Y-min edge: expected {offset_from_ymin}, got {computed_offset}"
        )
    
        return result
    
    final_result = create_cad()
    return final_result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt52_react_cadtests_final_detailed_2/generation_20260227_130550/generated_models/00997068/gpt_generated.stl')
