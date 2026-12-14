
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Parameters (mm)
    length = 300.0          # pipe length along +Z
    outer_x = 40.0          # outer width (X)
    outer_y = 25.0          # outer height (Y)
    wall = 2.5              # wall thickness

    inner_x = outer_x - 2 * wall
    inner_y = outer_y - 2 * wall
    if inner_x <= 0 or inner_y <= 0:
        raise ValueError("Wall thickness too large for given outer dimensions.")

    # Create a rectangular tube by extruding an outer rectangle and cutting an inner rectangle
    final_result = (
        cq.Workplane("XY")
        .rect(outer_x, outer_y)
        .extrude(length)
        .faces(">Z").workplane()
        .rect(inner_x, inner_y)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670259/gpt_generated.stl")