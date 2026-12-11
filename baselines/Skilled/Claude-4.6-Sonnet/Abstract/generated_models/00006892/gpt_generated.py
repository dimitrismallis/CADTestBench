
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 100.0
    width  = 30.0
    height = 20.0

    # Radius of the semi-circle cut (fits within the width)
    semi_radius = width / 2.0  # 15 mm

    # Create the base rectangular prism
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Create the semi-circle cutting tool:
    # The semi-circle runs along the length (X-axis).
    # We sketch on the XZ plane (the side face along the length),
    # draw a half-circle profile, and extrude it through the full width (Y-axis).
    cutter = (
        cq.Workplane("XZ")
        .moveTo(0, 0)                          # center of the semi-circle at origin
        .lineTo(-length / 2.0, 0)             # left end
        .lineTo(-length / 2.0, semi_radius)   # up to arc start
        .threePointArc((0, semi_radius), (length / 2.0, semi_radius))  # arc across top
        .lineTo(length / 2.0, 0)              # back down right
        .close()
        .extrude(width, both=True)            # extrude through full width
    )

    # Cut the semi-circle shape from the top of the rectangular prism
    result = base.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00006892/gpt_generated.stl")