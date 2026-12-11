
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    diameter = 0.955953
    radius = diameter / 2.0
    width = 0.295686

    trap_base = 0.163062
    trap_top = trap_base  # as specified
    offset = 0.698688
    trap_h = diameter - offset  # height of trapezium

    # --- Base circle sketch ---
    wp = cq.Workplane("XY")
    base = wp.circle(radius)

    # --- Trapezium cut from the top of the circle (in 2D) ---
    # Place an isosceles trapezium centered on X, with its top edge near the circle's top.
    # Top edge at y = +radius, bottom edge at y = +radius - trap_h.
    y_top = radius
    y_bot = radius - trap_h

    trapezium_wire = (
        cq.Workplane("XY")
        .moveTo(-trap_top / 2.0, y_top)
        .lineTo(trap_top / 2.0, y_top)
        .lineTo(trap_base / 2.0, y_bot)
        .lineTo(-trap_base / 2.0, y_bot)
        .close()
    )

    # Cut the trapezium sector out of the circle profile, then extrude
    profile = base.cut(trapezium_wire)
    solid = profile.extrude(width)

    # --- Translate as requested ---
    final_result = solid.translate((0, width / 2.0, -0.272116))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681831/gpt_generated.stl")