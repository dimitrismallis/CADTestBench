
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    R = 25.0          # main circle radius
    H = 20.0          # extrusion height

    # Trapezium (isosceles trapezoid) cutout parameters (at the "top" of the circle, +Y side)
    cut_depth = 8.0   # how far down from the top of the circle the cut goes
    top_w = 10.0      # width of trapezium at the circle top (y = +R)
    bot_w = 16.0      # width of trapezium at the bottom of the cut (y = +R - cut_depth)

    y_top = R
    y_bot = R - cut_depth

    # --- Base sketch: circle minus trapezium cutout ---
    wp = cq.Workplane("XY")

    # Main disk profile
    profile = wp.circle(R)

    # Define an isosceles trapezium to subtract (centered on X=0, near +Y)
    # Points ordered around the trapezoid
    trap_pts = [
        (-top_w / 2.0, y_top),
        ( top_w / 2.0, y_top),
        ( bot_w / 2.0, y_bot),
        (-bot_w / 2.0, y_bot),
    ]

    # Subtract the trapezium from the circle sketch, then extrude
    final_result = (
        profile
        .polyline(trap_pts).close()
        .extrude(H, combine="cut")   # cut the trapezium prism out of the cylinder
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681831/gpt_generated.stl")