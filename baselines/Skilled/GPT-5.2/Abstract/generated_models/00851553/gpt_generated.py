
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    top_w = 40.0
    top_l = 3.0 * top_w
    top_depth = top_w  # thickness/height of the upper part

    wall = 4.0  # shell thickness for hollow top

    leg_w = 14.0
    leg_l = 3.0 * leg_w
    leg_h = 55.0  # downward from underside of top

    rod_d = 0.9 * leg_w
    rod_z = -top_depth / 2.0 - leg_h + rod_d / 2.0 + 2.0  # near the bottom of legs

    # --- Upper hollow "bench top" ---
    top = (
        cq.Workplane("XY")
        .box(top_l, top_w, top_depth, centered=True)
        # hollow from the top face to create a tray-like top
        .faces(">Z")
        .shell(-wall)
    )

    # --- Legs (two rectangular prisms) ---
    # Place legs near left/right ends, centered in Y, attached to underside of top
    x_leg = top_l / 2.0 - leg_w / 2.0 - wall  # inset a bit from the ends
    legs = (
        cq.Workplane("XY")
        .pushPoints([(-x_leg, 0.0), (x_leg, 0.0)])
        .rect(leg_w, leg_l)
        .extrude(leg_h, dir=(0, 0, -1), combine=False)
    )

    bench = top.union(legs)

    # --- Connecting rod between legs (along X) ---
    # Span between inner faces of legs
    inner_span = 2.0 * x_leg - leg_w
    rod = (
        cq.Workplane("XY", origin=(0, 0, rod_z))
        .cylinder(inner_span, rod_d / 2.0, direct=(1, 0, 0), angle=360)
    )

    final_result = bench.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00851553/gpt_generated.stl")