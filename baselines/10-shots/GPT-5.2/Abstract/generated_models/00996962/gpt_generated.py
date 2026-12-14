
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    height = 90.0
    width = (2.0 / 3.0) * height   # width about 2/3 of height
    thickness = 12.0              # plate extrusion thickness

    slot_width = 12.0             # narrow slot width
    slot_depth = thickness + 2.0  # cut fully through (with a little extra)

    # --- Base plate ---
    plate = (
        cq.Workplane("XY")
        .rect(width, height)
        .extrude(thickness)
    )

    # --- Slotted groove: sketch on the front profile and cut through ---
    # "Front profile" interpreted as the YZ face at +X (right side face).
    result = (
        plate
        .faces(">X").workplane(centerOption="CenterOfMass")
        .rect(slot_width, height)     # runs from bottom to top
        .cutBlind(-slot_depth)        # cut through the plate
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00996962/gpt_generated.stl")