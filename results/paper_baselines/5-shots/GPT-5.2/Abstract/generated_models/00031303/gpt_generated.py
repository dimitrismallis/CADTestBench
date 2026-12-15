
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    semi_diam = 40.0                 # diameter of the bottom semicircle
    semi_r = semi_diam / 2.0
    rect_w = semi_diam               # rectangle width matches semicircle diameter
    rect_h = 30.0                    # rectangle height above the semicircle diameter line
    thickness = 6.0                  # extrusion height

    # Hole: 1/4 the diameter of the semicircle
    hole_diam = semi_diam / 4.0

    # --- Build 2D "tag" profile: rectangle + bottom semicircle (union) ---
    # Place the rectangle so its bottom edge is at y=0, and the semicircle sits below it.
    profile = (
        cq.Workplane("XY")
        .rect(rect_w, rect_h, centered=True)
        .translate((0, rect_h / 2.0))          # move rectangle up so bottom is at y=0
        .union(
            cq.Workplane("XY")
            .circle(semi_r)
            .intersect(
                cq.Workplane("XY").rect(2 * semi_r, semi_r, centered=True).translate((0, -semi_r / 2.0))
            )  # keep only the bottom half of the circle (a semicircle)
        )
    )

    # Extrude the filled U-shaped/tag-like profile
    solid = profile.extrude(thickness)

    # --- Circular cutout at the center of the semicircle ---
    # Semicircle center is at (0, 0) in this construction.
    result = (
        solid
        .faces(">Z").workplane()
        .pushPoints([(0.0, 0.0)])
        .hole(hole_diam)  # through-hole (cuts full height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00031303/gpt_generated.stl")