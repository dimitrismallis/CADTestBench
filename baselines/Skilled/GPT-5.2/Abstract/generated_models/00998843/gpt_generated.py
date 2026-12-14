
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 80.0          # overall length of the base block (X)
    base_width = 40.0      # base block width (Y)
    step_width = 24.0      # upper block width (Y), smaller than base_width
    height = 20.0          # height of each tier (Z)
    hole_d = 12.0          # through hole diameter

    # Place the upper block at one end of the base (positive X end)
    # Upper block spans x in [length/2 - step_len, length/2]
    step_len = length / 2.0

    # Center of the upper block in X (for hole placement)
    step_center_x = (length / 2.0) - (step_len / 2.0)

    # --- Build model ---
    base = cq.Workplane("XY").rect(length, base_width).extrude(height)

    step = (
        cq.Workplane("XY")
        .center(step_center_x, 0)
        .rect(step_len, step_width)
        .extrude(height)
    )

    model = base.union(step)

    # Hole through both tiers, centered on the upper block footprint
    model = (
        model
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(step_center_x, 0)
        .hole(hole_d)
    )

    final_result = model
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00998843/gpt_generated.stl")