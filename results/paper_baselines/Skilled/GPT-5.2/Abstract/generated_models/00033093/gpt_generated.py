
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_len = 80.0   # X
    plate_wid = 40.0   # Y
    plate_thk = 6.0    # Z

    hole_d = 6.0
    hole_offset_y = 10.0   # offset from centerline (Y=0), symmetric about center
    hole_x = 0.0           # keep on center in X; holes are parallel (both along Z)

    # --- Base plate: sketch rectangle then extrude ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_len, plate_wid)
        .extrude(plate_thk)
    )

    # --- Cut two symmetric holes (parallel through-holes along Z) ---
    final_result = (
        plate
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(hole_x, hole_offset_y), (hole_x, -hole_offset_y)])
        .circle(hole_d / 2.0)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00033093/gpt_generated.stl")