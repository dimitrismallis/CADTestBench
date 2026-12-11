
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_r = 20.0
    height = 12.0

    hole_r = outer_r * 0.5  # about half the outer radius

    # Channel (square cut) parameters
    channel_side = 6.0
    # Place the square so it is connected to (tangent to) the outer edge at +X
    channel_center_x = outer_r + channel_side / 2.0

    # --- Build base cylinder ---
    base = cq.Workplane("XY").circle(outer_r).extrude(height)

    # --- Cut center hole (through all) ---
    base = (
        base.faces(">Z")
        .workplane()
        .circle(hole_r)
        .cutThruAll()
    )

    # --- Cut square channel along full height (through all) ---
    base = (
        base.faces(">Z")
        .workplane()
        .center(channel_center_x, 0)
        .rect(channel_side, channel_side)
        .cutThruAll()
    )

    final_result = base
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00672309/gpt_generated.stl")