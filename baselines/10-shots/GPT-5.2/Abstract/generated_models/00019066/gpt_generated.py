
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    width = 20.0
    length = 1.5 * width          # rectangle length ~1.5x width
    base_thickness = 2.0          # "marginally extruded" thickness

    rod_height = 3.0 * length     # rod height is 3x rectangle length
    rod_x = 2.0                   # very small rod footprint
    rod_y = 2.0

    # --- Base plate (centered on origin) ---
    base = cq.Workplane("XY").box(length, width, base_thickness, centered=True)

    # --- Rod at one top corner (choose +X,+Y corner on the top face) ---
    # Place rod so its bottom sits on the top surface of the base.
    x_corner = (length / 2.0) - (rod_x / 2.0)
    y_corner = (width / 2.0) - (rod_y / 2.0)
    z_center = (base_thickness / 2.0) + (rod_height / 2.0)

    rod = (
        cq.Workplane("XY")
        .center(x_corner, y_corner)
        .box(rod_x, rod_y, rod_height, centered=(True, True, True))
        .translate((0, 0, z_center))
    )

    final_result = base.union(rod)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00019066/gpt_generated.stl")