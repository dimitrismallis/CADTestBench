
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 80.0          # "large" cylinder diameter
    cyl_h = 15.0          # "short" cylinder height

    center_hole_d = cyl_d / 8.0   # 1/8th of cylinder diameter

    small_hole_d = center_hole_d / 2.5  # "even smaller" holes (adjust as desired)
    bolt_circle_r = center_hole_d * 1.2 # radius from center for the triangular pattern

    # --- Base cylinder ---
    result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # --- Center through-hole ---
    result = (
        result
        .faces(">Z").workplane()
        .hole(center_hole_d)
    )

    # --- Three smaller through-holes in a triangular formation around the center ---
    # Place 3 points equally spaced (120° apart) on a circle around the center.
    pts = []
    for i in range(3):
        ang = math.radians(90 + i * 120)  # start at 90° for a "point-up" triangle
        pts.append((bolt_circle_r * math.cos(ang), bolt_circle_r * math.sin(ang)))

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(pts)
        .hole(small_hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997300/gpt_generated.stl")