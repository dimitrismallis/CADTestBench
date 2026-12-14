
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_len = 0.051687   # along X
    rect_wid = 0.120604   # along Y

    trap_base = rect_len  # attached to the rectangle's shorter edge
    trap_top = trap_base * 0.6   # chosen (not specified) to make an isosceles trapezium
    trap_h = rect_wid * 0.5      # chosen (not specified)

    height = 0.75

    # Build a 2D profile on XY:
    # Rectangle is centered at origin.
    # Trapezium is attached to the rectangle's +X short edge (x = +rect_len/2),
    # extending further in +X direction.
    x_attach = rect_len / 2.0
    x_far = x_attach + trap_h

    yb = trap_base / 2.0
    yt = trap_top / 2.0

    profile = (
        cq.Workplane("XY")
        # rectangle
        .rect(rect_len, rect_wid)
        # trapezium (isosceles) attached to +X edge of rectangle
        .moveTo(x_attach, -yb)
        .lineTo(x_attach,  yb)
        .lineTo(x_far,     yt)
        .lineTo(x_far,    -yt)
        .close()
        # make a single face from the combined wires
        .combine()
    )

    final_result = profile.extrude(height)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670457/gpt_generated.stl")