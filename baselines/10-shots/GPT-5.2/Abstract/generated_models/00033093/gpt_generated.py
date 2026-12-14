
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    plate_len = 80.0
    plate_wid = 50.0
    plate_thk = 6.0

    hole_d = 6.0
    hole_offset_y = 10.0  # symmetric offset from the centerline (Y=0)

    # --- Base plate: sketch rectangle then extrude ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_len, plate_wid)
        .extrude(plate_thk)
    )

    # --- Cut two small symmetric holes (parallel, through Z) ---
    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints([(0.0, hole_offset_y), (0.0, -hole_offset_y)])
        .hole(hole_d)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00033093/gpt_generated.stl")