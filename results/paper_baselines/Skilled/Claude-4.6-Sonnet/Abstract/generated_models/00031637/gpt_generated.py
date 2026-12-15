
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 80.0
    width  = 20.0
    height = 10.0

    # Cutout dimensions
    cut_length = length / 4   # 1/4th the length
    cut_width  = width        # same width
    cut_height = height * 3/4 # 3/4th the height

    # --- Main rectangular prism (centered at origin) ---
    main_box = cq.Workplane("XY").box(length, width, height)

    # --- Cutout box ---
    # The cutout is on the right side (+X direction).
    # Main box spans from -length/2 to +length/2 in X.
    # We want the cutout flush with the right face (+X side).
    # Cutout center X = (length/2) - (cut_length/2)
    # Cutout is aligned to the bottom (starts at Z = -height/2),
    # so its center Z = -height/2 + cut_height/2
    cut_center_x = (length / 2) - (cut_length / 2)
    cut_center_y = 0
    cut_center_z = -height / 2 + cut_height / 2

    cut_box = (
        cq.Workplane("XY")
        .center(cut_center_x, cut_center_y)
        .box(cut_length, cut_width, cut_height, centered=(True, True, False))
        .translate((0, 0, -height / 2))
    )

    # --- Subtract the cutout from the main box ---
    final_result = main_box.cut(cut_box)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00031637/gpt_generated.stl")