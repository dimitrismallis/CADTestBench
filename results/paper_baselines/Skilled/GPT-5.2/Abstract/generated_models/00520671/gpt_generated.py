
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    r1 = 20.0      # outer cylinder radius
    h1 = 6.0       # outer cylinder height (slightly extruded)

    r2 = 8.0       # inner (middle) cylinder radius
    h2 = 12.0      # inner cylinder height (extruded more)

    cut_w = 6.0    # rectangle cut width (X direction)
    cut_h = 4.0    # rectangle cut height (Y direction)
    cut_depth = h1 # cut through the outer cylinder height

    # Place the rectangle to the right of the inner cylinder, but still inside the outer cylinder
    # (a small clearance so it doesn't exactly touch the inner cylinder)
    clearance = 1.0
    cut_x = r2 + clearance + cut_w / 2.0
    cut_y = 0.0

    # --- Model ---
    outer = cq.Workplane("XY").circle(r1).extrude(h1)

    inner = (
        cq.Workplane("XY")
        .circle(r2)
        .extrude(h2)
    )

    # Cut a small rectangle from the outer cylinder, positioned on the right side of the inner cylinder
    cut_rect = (
        cq.Workplane("XY")
        .center(cut_x, cut_y)
        .rect(cut_w, cut_h)
        .extrude(cut_depth)
    )

    final_result = outer.union(inner).cut(cut_rect)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520671/gpt_generated.stl")