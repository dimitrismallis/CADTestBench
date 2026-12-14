
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    L = 1.48234
    W = 0.413495
    H = 0.039009

    # Cutouts (rectangular pockets cut through the full height)
    right_len = 0.147465
    right_wid = 0.183609
    right_offset_from_edge = 0.115044  # from right outer edge to cutout's right edge

    left_len = 0.320737
    left_wid = 0.187173
    left_offset_from_edge = 0.101171   # from left outer edge to cutout's left edge

    # --- Base solid (centered on origin in XY, centered in Z by default) ---
    base = cq.Workplane("XY").box(L, W, H, centered=True)

    # Compute cutout center positions in X (cutouts centered in Y)
    x_right_edge = L / 2.0
    x_left_edge = -L / 2.0

    # Right cutout: its right edge is offset from the part's right edge
    x_right_cut_center = (x_right_edge - right_offset_from_edge) - right_len / 2.0

    # Left cutout: its left edge is offset from the part's left edge
    x_left_cut_center = (x_left_edge + left_offset_from_edge) + left_len / 2.0

    # --- Apply cutouts from the top face, cutting through all ---
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(x_left_cut_center, 0.0), (x_right_cut_center, 0.0)])
        .rect(left_len, left_wid)   # first point uses this rect size...
        .cutThruAll()
    )

    # The above rect() applies to all pending points with same size; we need different sizes.
    # So do the two cuts separately for correctness:
    result = (
        base
        .faces(">Z").workplane()
        .center(x_left_cut_center, 0.0).rect(left_len, left_wid).cutThruAll()
        .faces(">Z").workplane()
        .center(x_right_cut_center, 0.0).rect(right_len, right_wid).cutThruAll()
    )

    # --- Final translation: slight +X shift and raise by half height ---
    final_result = result.translate((0.008832, 0.0, H / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00999126/gpt_generated.stl")