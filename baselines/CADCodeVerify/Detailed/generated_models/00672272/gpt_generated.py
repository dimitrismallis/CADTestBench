import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.647727
    rect_width = 0.051136
    rect_height = 0.025568

    square_length = rect_length / 16    # 0.040483
    square_width = rect_width           # 0.051136
    square_height = rect_height / 3     # 0.008523

    # Main rectangle (centered at origin)
    base = cq.Workplane("XY").box(rect_length, rect_width, rect_height, centered=True)

    # Calculate positions for the two squares (centered on each short edge)
    x_offset = (rect_length / 2)
    y_offset = 0
    z_offset = (rect_height - square_height) / 2

    # First square (positive X end)
    square1 = (
        cq.Workplane("XY")
        .center(x_offset, 0)
        .box(square_length, square_width, square_height, centered=(True, True, False))
        .translate((square_length/2, 0, z_offset))
    )

    # Second square (negative X end)
    square2 = (
        cq.Workplane("XY")
        .center(-x_offset, 0)
        .box(square_length, square_width, square_height, centered=(True, True, False))
        .translate((-square_length/2, 0, z_offset))
    )

    # Combine all parts
    result = base.union(square1).union(square2)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672272/gpt_generated.stl')