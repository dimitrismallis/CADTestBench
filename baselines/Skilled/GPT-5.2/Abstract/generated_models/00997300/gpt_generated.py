
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    cyl_d = 80.0          # main cylinder diameter (mm)
    cyl_h = 15.0          # main cylinder height (mm) - "short"

    center_hole_d = cyl_d / 8.0  # 1/8th of cylinder diameter

    small_hole_d = center_hole_d / 2.5  # "even smaller" holes
    bolt_circle_r = center_hole_d * 1.2 # radius for triangular pattern around center

    # --- Base solid: large short cylinder ---
    result = cq.Workplane("XY").cylinder(cyl_h, cyl_d / 2.0)

    # --- Center through-hole ---
    result = (
        result
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .hole(center_hole_d)
    )

    # --- Three smaller holes in a triangular formation around the center hole ---
    # Place 3 points equally spaced (120°) on a circle around the center.
    pts = []
    for i in range(3):
        ang = math.radians(90 + i * 120)  # start at +Y, then 120° steps
        pts.append((bolt_circle_r * math.cos(ang), bolt_circle_r * math.sin(ang)))

    result = (
        result
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(pts)
        .hole(small_hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997300/gpt_generated.stl")