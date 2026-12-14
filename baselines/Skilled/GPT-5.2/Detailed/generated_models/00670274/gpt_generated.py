
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 0.333015
    width = 0.908225
    height = 0.006055

    cut_w = 0.090822
    cut_h = 0.090822
    cut_depth = height  # as deep as the rectangle height (through the full thickness)

    # --- Base solid (centered on origin in XY, extruded +Z) ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # Corner cutout center positions (relative to rectangle center)
    x_off = length / 2 - cut_w / 2
    y_off = width / 2 - cut_h / 2
    corner_pts = [
        ( x_off,  y_off),
        ( x_off, -y_off),
        (-x_off,  y_off),
        (-x_off, -y_off),
    ]

    # --- Cut four square pockets from the top face ---
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(corner_pts)
        .rect(cut_w, cut_h)
        .cutBlind(-cut_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670274/gpt_generated.stl")