
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.125
    width = 1.5
    height = 0.039474

    hole_d = 0.059211
    inset_len = 0.108553   # inset from left edge along length (X)
    inset_wid = 0.098684   # inset from top/bottom edges along width (Y)

    # Base "page"
    page = cq.Workplane("XY").rect(length, width).extrude(height)

    # Hole centers on the left side (negative X), near top and bottom (±Y)
    x_hole = -length / 2 + inset_len
    y_top =  width / 2 - inset_wid
    y_bot = -width / 2 + inset_wid

    final_result = (
        page
        .faces(">Z")
        .workplane()
        .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670454/gpt_generated.stl")