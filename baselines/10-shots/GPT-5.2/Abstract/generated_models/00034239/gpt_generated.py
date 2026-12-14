
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    plate_w = 60.0
    plate_h = 60.0
    plate_t = 8.0

    large_hole_d = 30.0
    small_hole_d = 8.0
    small_hole_offset_x = 22.0  # center-to-center offset from the large hole

    # Base rectangle extruded
    result = (
        cq.Workplane("XY")
        .rect(plate_w, plate_h)
        .extrude(plate_t)
        # Cut holes from the top face
        .faces(">Z").workplane()
        .hole(large_hole_d)  # large center hole
        .pushPoints([(-small_hole_offset_x, 0.0), (small_hole_offset_x, 0.0)])
        .hole(small_hole_d)  # two small holes left/right
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00034239/gpt_generated.stl")