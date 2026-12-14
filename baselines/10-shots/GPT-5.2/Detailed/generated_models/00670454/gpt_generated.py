
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 1.125
    width = 1.5
    height = 0.039474

    hole_dia = 0.059211
    inset_len = 0.108553   # inset from left edge along length (X)
    inset_wid = 0.098684   # inset from top/bottom edges along width (Y)

    # Base "page"
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Hole centers on the top face:
    # Left edge is at x = -length/2, so inset puts center at:
    x_hole = -length / 2.0 + inset_len
    # Top/bottom edges are at y = +/- width/2, inset from each:
    y_top = width / 2.0 - inset_wid
    y_bot = -width / 2.0 + inset_wid

    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(x_hole, y_top), (x_hole, y_bot)])
        .hole(hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670454/gpt_generated.stl")