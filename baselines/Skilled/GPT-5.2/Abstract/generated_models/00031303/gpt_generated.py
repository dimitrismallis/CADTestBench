
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    rect_w = 40.0          # width of the rectangular portion
    rect_h = 30.0          # height of the rectangular portion (above the semicircle)
    semi_r = rect_w / 2.0  # semicircle radius (matches rectangle width)
    thickness = 4.0        # extrusion height

    # Cutout: same height as the solid, diameter is 1/4 of the semicircle diameter
    hole_d = (2.0 * semi_r) / 4.0  # = semi_r/2

    # --- Build 2D "tag" profile: rectangle + bottom semicircle ---
    # Place rectangle so its bottom edge is at y=0, and semicircle is centered at (0,0) below it.
    profile = (
        cq.Workplane("XY")
        .center(0, rect_h / 2.0)
        .rect(rect_w, rect_h)
        .center(0, -rect_h / 2.0)
        .circle(semi_r)
        .combine()
    )

    # Extrude to thickness
    tag = profile.extrude(thickness)

    # --- Circular cutout at the center of the semicircle (0,0), through full height ---
    tag = (
        tag.faces(">Z")
        .workplane(centerOption="ProjectedOrigin")
        .center(0, -rect_h / 2.0)  # move from rectangle-centered origin back to semicircle center
        .hole(hole_d)
    )

    final_result = tag
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00031303/gpt_generated.stl")