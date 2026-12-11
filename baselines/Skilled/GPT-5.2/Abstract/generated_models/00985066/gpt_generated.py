
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_w = 80.0          # overall width of the "U" (X direction in sketch)
    outer_h = 50.0          # overall height of the "U" (Y direction in sketch)
    leg_w = 16.0            # width of each upright column (legs)  (slightly larger)
    top_thk = 10.0          # thickness of the horizontal section (top bar)
    depth = 40.0            # extrusion depth (Z)

    # Derived
    inner_w = outer_w - 2.0 * leg_w
    inner_h = outer_h - top_thk
    if inner_w <= 0 or inner_h <= 0:
        raise ValueError("Invalid dimensions: inner opening must be positive.")

    # --- Build a 2D "U" profile: outer rectangle minus inner rectangle (open at bottom) ---
    # Outer: centered at origin
    # Inner void: centered in X, shifted upward so it touches the top bar, leaving legs thicker than top bar
    u_profile = (
        cq.Workplane("XY")
        .rect(outer_w, outer_h)
        .rect(inner_w, inner_h)
        .extrude(depth)
    )

    final_result = u_profile
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00985066/gpt_generated.stl")