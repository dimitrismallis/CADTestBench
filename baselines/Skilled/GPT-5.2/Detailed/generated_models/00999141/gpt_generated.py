
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    bottom_len = 0.628103
    top_len = 0.240157
    height = 0.722001
    top_shift_right = 0.009237   # top edge center relative to bottom edge center
    thickness = 0.011084
    final_shift_left = 0.018474  # translate whole solid left in X

    # --- Build 2D trapezium (isosceles in size, with specified top shift) ---
    # Coordinate system: XY sketch plane, +Z up.
    # Place bottom edge centered at x=0, y=0; top edge at y=height.
    x_bl = -bottom_len / 2.0
    x_br =  bottom_len / 2.0

    x_tl = top_shift_right - top_len / 2.0
    x_tr = top_shift_right + top_len / 2.0

    # Sketch as a closed wire: BL -> BR -> TR -> TL -> close
    plate = (
        cq.Workplane("XY")
        .moveTo(x_bl, 0)
        .lineTo(x_br, 0)
        .lineTo(x_tr, height)
        .lineTo(x_tl, height)
        .close()
        .extrude(thickness)
        .translate((-final_shift_left, 0, 0))
    )

    final_result = plate
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00999141/gpt_generated.stl")