
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    width = 20.0
    length = 1.5 * width          # length is ~1.5x width
    base_thickness = 2.0          # marginal extrusion

    rod_side = 2.0                # very small rectangular rod cross-section
    rod_height = 3.0 * length     # rod height is 3x rectangle length

    # --- Base plate (centered on origin) ---
    base = cq.Workplane("XY").box(length, width, base_thickness, centered=True)

    # --- Rod from one top corner (choose +X,+Y corner) ---
    # Place rod so its bottom sits on the top face, and its outer faces align to the corner.
    x_corner = length / 2.0
    y_corner = width / 2.0
    z_top = base_thickness / 2.0

    rod = (
        cq.Workplane("XY")
        .box(rod_side, rod_side, rod_height, centered=True)
        .translate((
            x_corner - rod_side / 2.0,
            y_corner - rod_side / 2.0,
            z_top + rod_height / 2.0
        ))
    )

    final_result = base.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00019066/gpt_generated.stl")