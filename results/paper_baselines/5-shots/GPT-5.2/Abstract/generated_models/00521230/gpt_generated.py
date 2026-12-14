
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    cyl_d = 20.0          # cylinder diameter
    cyl_h = 160.0         # long & thin cylinder height

    hole_d = cyl_d * 0.85 # slightly smaller than cylinder diameter

    # Hole positions (on the XY plane, holes drilled along +Z through the cylinder)
    # One near the "top" (positive Y), two near the "bottom" (negative Y).
    y_top = 55.0
    y_bot = -55.0

    # Bottom holes: one slightly closer to center (smaller |x|)
    x_bot_close = 3.0
    x_bot_far = 7.0

    # --- Build cylinder ---
    result = (
        cq.Workplane("XY")
        .circle(cyl_d / 2.0)
        .extrude(cyl_h)
    )

    # --- Cut three through-holes ---
    hole_pts = [
        (0.0, y_top),            # near top
        (x_bot_close, y_bot),     # near bottom, closer to center
        (-x_bot_far, y_bot),      # near bottom, farther from center
    ]

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00521230/gpt_generated.stl")