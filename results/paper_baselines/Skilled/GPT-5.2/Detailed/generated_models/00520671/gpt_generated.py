
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    d1 = 1.5
    r1 = d1 / 2.0
    h1 = 0.06

    d2 = 0.75
    r2 = d2 / 2.0
    h2 = 0.375

    rect_len_x = 0.21   # length along X
    rect_w_y   = 0.45   # width along Y
    pad_from_outer_edge = 0.12  # padding from outer edge of first cylinder (in +X direction)

    # --- Base cylinder (centered on origin, extruded upward) ---
    base = cq.Workplane("XY").circle(r1).extrude(h1)

    # --- Second (inner) cylinder, centered, extruded upward from the same base plane ---
    boss = cq.Workplane("XY").circle(r2).extrude(h2)

    part = base.union(boss)

    # --- Rectangular cut from the first cylinder (cut through the base height) ---
    # Place rectangle on the right side of the second cylinder, with its right edge
    # inset by pad_from_outer_edge from the outer edge of the first cylinder.
    # Outer edge at +r1, so rectangle right edge at x = r1 - pad.
    # Rectangle centered at x = (right_edge - rect_len_x/2)
    rect_right_edge_x = r1 - pad_from_outer_edge
    rect_center_x = rect_right_edge_x - rect_len_x / 2.0

    part = (
        part
        .faces(">Z").workplane()
        .center(rect_center_x, 0)
        .rect(rect_len_x, rect_w_y)
        .cutBlind(-h1)  # cut only through the first cylinder height
    )

    final_result = part
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520671/gpt_generated.stl")