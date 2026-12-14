
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_w = 80.0
    plate_h = 60.0
    plate_t = 8.0

    big_hole_d = 40.0
    small_hole_d = 10.0
    small_hole_offset_x = 25.0  # center-to-center from big hole

    # --- Base plate ---
    plate = cq.Workplane("XY").rect(plate_w, plate_h).extrude(plate_t)

    # --- Holes (cut through) ---
    holes = (
        plate.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(big_hole_d / 2.0)
        .cutThruAll()
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(-small_hole_offset_x, 0.0), (small_hole_offset_x, 0.0)])
        .circle(small_hole_d / 2.0)
        .cutThruAll()
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00034239/gpt_generated.stl")