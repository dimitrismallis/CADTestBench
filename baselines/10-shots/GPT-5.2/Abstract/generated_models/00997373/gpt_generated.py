
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    length = 80.0          # long side (X)
    width = 30.0           # short side (Y)
    thickness = 6.0        # small extrusion amount (Z)

    hole_d = 4.0
    hole_spacing = 10.0    # spacing along the short side (Y)
    edge_offset_x = 12.0   # move holes toward one side along X
    edge_offset_y = 6.0    # keep holes away from the Y edges

    # Base rectangular solid
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # Three holes aligned with the smaller side (along Y), toward one side (negative X)
    y_positions = [-hole_spacing, 0.0, hole_spacing]
    x_pos = -length / 2.0 + edge_offset_x

    # Ensure holes stay within the rectangle in Y
    max_y = width / 2.0 - edge_offset_y
    y_positions = [max(-max_y, min(max_y, y)) for y in y_positions]

    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(x_pos, y) for y in y_positions])
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997373/gpt_generated.stl")