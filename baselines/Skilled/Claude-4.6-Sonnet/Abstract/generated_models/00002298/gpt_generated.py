
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    rect_length = 100.0
    rect_width  = 60.0
    rect_height = 5.0   # slight extrusion

    cutout_length = 30.0
    cutout_width  = rect_width  # full width so it cuts through
    cutout_height = rect_height + 2.0  # slightly taller to ensure clean cut

    # The cutout is centered at the midpoint of the rectangle's length (x=0)
    # and positioned slightly above the midpoint of the height (z > rect_height/2)
    cutout_z_center = rect_height * 0.65  # slightly above the vertical midpoint

    # --- Base rectangle (box), centered at origin ---
    base = cq.Workplane("XY").box(rect_length, rect_width, rect_height)

    # --- Cutout box ---
    # Centered at x=0 (midpoint of length), y=0 (full width), z=cutout_z_center
    cutout = (
        cq.Workplane("XY")
        .box(cutout_length, cutout_width, cutout_height, centered=(True, True, False))
        .translate((0, 0, cutout_z_center - rect_height / 2))
    )

    # --- Subtract cutout from base ---
    final_result = base.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00002298/gpt_generated.stl")