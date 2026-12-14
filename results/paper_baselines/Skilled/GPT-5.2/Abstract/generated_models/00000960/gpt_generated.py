
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    w1, h1 = 60.0, 40.0   # main rectangle size (X, Y)
    w2, h2 = 25.0, 16.0   # smaller rectangle size (X, Y)

    # Place the main rectangle centered at origin.
    # Place the smaller rectangle so its left edge touches the main rectangle's right edge,
    # and its bottom starts halfway up the main rectangle.
    x2_center = (w1 / 2.0) + (w2 / 2.0)
    y2_center = (-h1 / 2.0) + (h1 / 2.0) + (h2 / 2.0)  # bottom at y=0 (halfway up)

    final_result = (
        cq.Workplane("XY")
        .rect(w1, h1)
        .center(x2_center, y2_center)
        .rect(w2, h2)
        .extrude(5.0)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00000960/gpt_generated.stl")