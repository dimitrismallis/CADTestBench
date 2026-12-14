
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_width = 100.0
    rect_height = 60.0
    extrude_depth = 5.0
    cutout_size = 10.0  # size of each square corner cutout

    # Create the base rectangle sketch and extrude it
    base = cq.Workplane("XY").rect(rect_width, rect_height).extrude(extrude_depth)

    # Calculate corner positions (centers of the square cutouts)
    half_w = rect_width / 2
    half_h = rect_height / 2
    half_c = cutout_size / 2

    corner_offsets = [
        ( half_w - half_c,  half_h - half_c),  # top-right
        (-half_w + half_c,  half_h - half_c),  # top-left
        ( half_w - half_c, -half_h + half_c),  # bottom-right
        (-half_w + half_c, -half_h + half_c),  # bottom-left
    ]

    # Cut square cutouts at each corner
    result = (
        base
        .faces(">Z")
        .workplane()
        .pushPoints(corner_offsets)
        .rect(cutout_size, cutout_size)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670274/gpt_generated.stl")