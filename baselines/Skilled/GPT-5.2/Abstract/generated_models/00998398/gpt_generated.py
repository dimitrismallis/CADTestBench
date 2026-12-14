
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Irregular pentagon in XY; bottom edge is shortest and flat (horizontal).
    pts = [
        (-12.0, 0.0),   # A: bottom-left
        ( 12.0, 0.0),   # B: bottom-right  -> shortest edge AB = 24
        ( 20.0, 22.0),  # C
        (  4.0, 36.0),  # D (top-ish)
        (-18.0, 24.0),  # E
    ]

    # "Height of the pentagon" interpreted as its Y-extent in the sketch
    ys = [p[1] for p in pts]
    pent_height = max(ys) - min(ys)  # here: 36 - 0 = 36

    # Extrude by an amount almost two times the height of the pentagon
    extrude_h = 1.9 * pent_height  # ~2x

    # --- Build ---
    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998398/gpt_generated.stl")