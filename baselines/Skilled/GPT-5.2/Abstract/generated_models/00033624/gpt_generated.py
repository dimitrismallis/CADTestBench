
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 120.0   # long direction (X)
    width  = 30.0    # short direction (Y)
    height = 10.0    # extrusion (Z)

    hole_d = 6.0
    end_offset = 12.0   # distance of hole centers from each end along X
    y_spacing = 14.0    # distance between the two holes along Y

    # --- Base solid: long rectangle extruded ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Two holes near the ends (one near each end) ---
    holes = (
        base.faces(">Z")
        .workplane()
        .pushPoints([(-length/2 + end_offset, 0), (length/2 - end_offset, 0)])
        .hole(hole_d)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00033624/gpt_generated.stl")