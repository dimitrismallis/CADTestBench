
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---

    # Parameters (mm)
    height = 60.0          # overall letter height
    stroke = 10.0          # stroke thickness
    leg_width = 18.0       # width of the diagonal leg (approx)
    extrude_h = 8.0        # extrusion thickness

    # "R" construction:
    # 1) Start with a vertical stem (left bar)
    stem = cq.Workplane("XY").rect(stroke, height).extrude(extrude_h)

    # 2) Add a top/bowl block on the right side (then carve a hole to make it look like an R)
    # Place a rectangle to the right of the stem, near the top half
    bowl_w = 32.0
    bowl_h = 30.0
    bowl_center_y = (height/2 - bowl_h/2)  # center of bowl in Y (top-ish)

    bowl = (
        cq.Workplane("XY")
        .center(stroke/2 + bowl_w/2, bowl_center_y)
        .rect(bowl_w, bowl_h)
        .extrude(extrude_h)
    )

    # 3) Union stem + bowl
    r_solid = stem.union(bowl)

    # 4) Carve an inner "counter" (hole) in the bowl to form the R's enclosed space
    inner_w = bowl_w - 2*stroke
    inner_h = bowl_h - 2*stroke
    inner = (
        cq.Workplane("XY")
        .center(stroke/2 + bowl_w/2, bowl_center_y + stroke*0.2)
        .rect(inner_w, inner_h)
        .extrude(extrude_h + 1.0)  # ensure full cut
    )
    r_solid = r_solid.cut(inner)

    # 5) Add diagonal leg from mid-right down to bottom-right
    # Create a rectangle and rotate it to form the leg, then union.
    leg_len = 45.0
    leg = (
        cq.Workplane("XY")
        .center(stroke/2 + 18.0, -height/2 + 18.0)
        .rect(leg_width, leg_len)
        .extrude(extrude_h)
        .rotate((0, 0, 0), (0, 0, 1), -35)
    )

    final_result = r_solid.union(leg)

    # Optional: soften edges slightly
    final_result = final_result.edges("|Z").fillet(1.0)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520638/gpt_generated.stl")