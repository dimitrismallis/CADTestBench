
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Units: CadQuery uses mm by default. Convert meters -> mm.
    m_to_mm = 1000.0

    # --- Parameters (in meters) ---
    vert_len_m = 0.036      # vertical rectangle length (in Y)
    width_m    = 0.0135     # common width (in X)
    height_m   = 0.9        # extrusion height (in Z)

    horiz_len_m = 0.24      # horizontal rectangle length (in Y)
    offset_below_top_m = 0.15  # place horizontal bar 0.15m below top

    # --- Convert to mm ---
    vert_len = vert_len_m * m_to_mm
    width    = width_m * m_to_mm
    height   = height_m * m_to_mm

    horiz_len = horiz_len_m * m_to_mm
    offset_below_top = offset_below_top_m * m_to_mm

    # Horizontal rectangle extrusion thickness (given as 0.036m)
    horiz_thickness = vert_len  # 0.036m -> mm

    # --- Build geometry ---
    # Vertical "stem": rectangle in XY, extruded in +Z
    stem = (
        cq.Workplane("XY")
        .rect(width, vert_len)     # X=width, Y=vertical length
        .extrude(height)           # Z height
    )

    # Place the horizontal bar so its center is at:
    # y = (top of stem) - offset_below_top, with stem centered at y=0
    # stem spans Y: [-vert_len/2, +vert_len/2]
    y_top = vert_len / 2.0
    y_bar_center = y_top - offset_below_top

    # Horizontal "cross" bar: same width in X, longer in Y, extruded in +Z
    # Union it with the stem to form a T shape.
    bar = (
        cq.Workplane("XY")
        .center(0, y_bar_center)
        .rect(width, horiz_len)        # X=width, Y=horizontal length
        .extrude(horiz_thickness)      # Z thickness = 0.036m
    )

    final_result = stem.union(bar)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998300/gpt_generated.stl")