
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    length = 120.0
    width = 30.0
    thickness = 8.0

    hole_diam = 6.0
    hole_offset_from_end = 12.0   # distance from each end along X
    hole_spacing_y = 14.0         # distance between the two holes along Y

    # Base: long rectangular plate extruded in +Z
    plate = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # Two holes near one end (the +X end), symmetric about centerline in Y
    holes = (
        plate.faces(">Z").workplane()
        .pushPoints([
            (length / 2 - hole_offset_from_end,  hole_spacing_y / 2),
            (length / 2 - hole_offset_from_end, -hole_spacing_y / 2),
        ])
        .hole(hole_diam)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00033624/gpt_generated.stl")