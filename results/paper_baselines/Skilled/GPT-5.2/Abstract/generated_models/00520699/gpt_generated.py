
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    bulb_r = 6.0            # radius of the bottom "bulb" circle
    bulb_h = 4.0            # extrusion height of the bulb
    stem_w = 4.0            # width of the long rectangle "stem"
    stem_l = 80.0           # length of the stem
    stem_h = 3.0            # extrusion height of the stem (slightly less than bulb_h)

    # --- Build bulb (small circle, slightly extruded) ---
    bulb = cq.Workplane("XY").circle(bulb_r).extrude(bulb_h)

    # --- Build stem (very long rectangle attached at the top edge of the circle) ---
    # Place rectangle so its bottom edge is tangent to the circle at y=+bulb_r
    # and centered in X.
    stem = (
        cq.Workplane("XY")
        .center(0, bulb_r + stem_l / 2.0)
        .rect(stem_w, stem_l)
        .extrude(stem_h)
    )

    # --- Union into final thermometer-like shape ---
    final_result = bulb.union(stem)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520699/gpt_generated.stl")