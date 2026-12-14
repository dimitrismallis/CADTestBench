
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    length_x = 0.00875   # along X
    width_y  = 0.74801   # along Y
    height_z = 0.03125   # along Z

    cut_w_y  = 0.1625    # cutout width along Y
    cut_h_x  = 0.0125    # cutout height along X (in-plane thickness)
    cut_from_left = 0.01875  # offset from left edge (X-min) to cutout's left edge

    # --- Base solid ---
    base = cq.Workplane("XY").box(length_x, width_y, height_z, centered=True)

    # --- Cutout placement ---
    # Interpret "bottom right" on the top face as:
    #   bottom = -Y side, right = +X side (on the XY plane view).
    # The cutout is defined on the top face and cut through the full thickness.
    #
    # Compute cutout center in the top-face workplane coordinates:
    x_min = -length_x / 2.0
    y_min = -width_y / 2.0

    cut_center_x = x_min + cut_from_left + cut_h_x / 2.0
    cut_center_y = y_min + cut_w_y / 2.0

    result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(cut_center_x, cut_center_y)
        .rect(cut_h_x, cut_w_y)
        .cutThruAll()
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997068/gpt_generated.stl")