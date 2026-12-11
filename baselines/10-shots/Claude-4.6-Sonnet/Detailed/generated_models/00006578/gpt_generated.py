
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.5
    width = 1.02857
    height = 0.17143
    hole_diameter = 0.095635
    inset_length = 0.263507
    inset_width = 0.219429

    # The box is centered at origin, so corner positions are at ±length/2, ±width/2
    # Inset from edges means:
    # x positions: ±(length/2 - inset_length)
    # y positions: ±(width/2 - inset_width)
    x_offset = length / 2 - inset_length
    y_offset = width / 2 - inset_width

    result = (
        cq.Workplane("XY")
        .box(length, width, height)
        .faces(">Z").workplane()
        .pushPoints([
            ( x_offset,  y_offset),
            ( x_offset, -y_offset),
            (-x_offset,  y_offset),
            (-x_offset, -y_offset),
        ])
        .hole(hole_diameter)
    )
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00006578/gpt_generated.stl")