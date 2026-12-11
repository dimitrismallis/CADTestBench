
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid parameters
    bottom_length = 0.628103
    top_length = 0.240157
    height = 0.722001
    extrude_depth = 0.011084
    top_offset_x = 0.009237      # top edge shifted right from bottom center
    translate_x = -0.018474      # final translation to the left

    # Bottom edge centered at origin
    half_bottom = bottom_length / 2.0
    half_top = top_length / 2.0

    # Bottom vertices (centered at x=0)
    bl = (-half_bottom, 0)
    br = ( half_bottom, 0)

    # Top vertices (centered at x = top_offset_x, at y = height)
    tl = (top_offset_x - half_top, height)
    tr = (top_offset_x + half_top, height)

    # Create the trapezoid sketch and extrude
    result = (
        cq.Workplane("XY")
        .moveTo(bl[0], bl[1])
        .lineTo(br[0], br[1])
        .lineTo(tr[0], tr[1])
        .lineTo(tl[0], tl[1])
        .close()
        .extrude(extrude_depth)
    )

    # Translate the shape to the left
    result = result.translate((translate_x, 0, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00999141/gpt_generated.stl")