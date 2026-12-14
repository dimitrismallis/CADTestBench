
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    bulb_r = 10.0                 # radius of the bottom "bulb" circle
    stem_w = 6.0                  # rectangle width
    stem_h = 7.0 * stem_w         # rectangle height (about 7x width)
    gap = 0.6                     # small gap so stem touches but doesn't fully merge with circle
    depth = 3.0                   # extrusion depth

    hole_d = 2.5                  # small circular hole diameter
    hole_edge_margin = 3.0        # distance down from top edge of stem to hole center

    # Place the stem so its bottom is just above the circle's top, leaving a small gap.
    # Circle center at (0,0). Circle top is at y=+bulb_r.
    stem_center_y = (bulb_r + gap) + stem_h / 2.0

    # Hole near the top edge of the stem
    hole_center_y = stem_center_y + (stem_h / 2.0 - hole_edge_margin)

    # --- Build 2D profile (closed area) and extrude ---
    # Use union of circle + rectangle (they are separated by a small gap, so they remain distinct islands),
    # then subtract a small hole in the stem.
    profile = (
        cq.Workplane("XY")
        .circle(bulb_r)
        .union(
            cq.Workplane("XY")
            .center(0, stem_center_y)
            .rect(stem_w, stem_h)
        )
    )

    final_result = (
        profile
        .extrude(depth)
        .faces(">Z").workplane()
        .center(0, hole_center_y)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998074/gpt_generated.stl")