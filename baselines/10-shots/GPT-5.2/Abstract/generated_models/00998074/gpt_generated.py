
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    bulb_r = 12.0                 # radius of the bottom "bulb"
    stem_w = 6.0                  # width of the thin rectangle
    stem_h = 7.0 * stem_w         # height ~7x width
    gap = 0.6                     # small gap so stem touches but doesn't fully merge with circle
    depth = 3.0                   # extrusion depth

    hole_r = 1.5                  # small circular hole radius
    hole_top_margin = 4.0         # distance down from top edge of stem to hole center

    # --- 2D sketch on XY plane ---
    # Circle centered at origin. Rectangle placed above it, centered on X,
    # with its bottom just above the circle's top by a small gap.
    circle_center = (0.0, 0.0)
    rect_bottom_y = bulb_r + gap
    rect_center_y = rect_bottom_y + stem_h / 2.0

    sketch = (
        cq.Workplane("XY")
        # Create a single closed face from the union of circle + rectangle
        .circle(bulb_r)
        .rect(stem_w, stem_h, centered=True)
        .translate((0.0, rect_center_y, 0.0))
        .combine()
    )

    # --- Extrude to 3D ---
    body = sketch.extrude(depth)

    # --- Hole near the top of the rectangle (through all) ---
    hole_center_y = rect_bottom_y + stem_h - hole_top_margin
    result = (
        body
        .faces(">Z").workplane()
        .center(0.0, hole_center_y)
        .hole(2.0 * hole_r)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00998074/gpt_generated.stl")