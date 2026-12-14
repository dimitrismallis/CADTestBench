
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Base rectangle
    w1 = 60.0   # X size
    d1 = 30.0   # Y size
    h1 = 4.0    # Z extrude

    # Second rectangle (narrower only on left/right => smaller X, same Y)
    side_shrink_each = 3.0
    w2 = w1 - 2.0 * side_shrink_each
    d2 = d1
    h2 = 3.0

    # Top "vertically opposite" isosceles trapezoid:
    # longer top base than the second rectangle, shorter bottom base
    top_extra_each = 2.0
    top_base = w2 + 2.0 * top_extra_each   # longer than second rectangle
    bottom_shrink_each = 4.0
    bottom_base = w2 - 2.0 * bottom_shrink_each
    trap_height_2d = 18.0   # trapezoid height in Y direction
    h3 = 6.0                # Z extrude

    # --- Model ---
    base = cq.Workplane("XY").rect(w1, d1).extrude(h1)

    second = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(w2, d2)
        .extrude(h2)
    )

    # Create an isosceles trapezoid profile on the top face of the second rectangle.
    # "Vertically opposite" here is interpreted as the trapezoid being flipped in Y:
    # the longer base is at +Y (top of the sketch), shorter base at -Y (bottom).
    y_top = trap_height_2d / 2.0
    y_bot = -trap_height_2d / 2.0
    x_top = top_base / 2.0
    x_bot = bottom_base / 2.0

    final_result = (
        second
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .moveTo(-x_bot, y_bot)      # bottom-left (shorter base) at y_bot
        .lineTo(x_bot, y_bot)       # bottom-right
        .lineTo(x_top, y_top)       # top-right (longer base) at y_top
        .lineTo(-x_top, y_top)      # top-left
        .close()
        .extrude(h3)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009843/gpt_generated.stl")