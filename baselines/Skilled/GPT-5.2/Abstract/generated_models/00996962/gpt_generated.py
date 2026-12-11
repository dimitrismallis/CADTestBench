
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_h = 60.0                      # overall height (Y)
    plate_w = (2.0 / 3.0) * plate_h     # overall width (X) ~ 2/3 of height
    plate_t = 12.0                      # thickness (Z)

    slot_w = 10.0                       # slot width (X)
    slot_h = plate_h                    # slot runs bottom-to-top
    slot_depth = plate_t                # cut through thickness

    # --- Base plate ---
    plate = cq.Workplane("XY").rect(plate_w, plate_h).extrude(plate_t)

    # --- Slotted groove: sketch on the front profile (XZ plane at Y = -plate_h/2) ---
    # On the front face, the sketch plane axes are X (horizontal) and Z (vertical).
    # Make the slot centered in X and spanning full height in Z (0..plate_t).
    result = (
        plate
        .faces("<Y").workplane(centerOption="CenterOfMass")
        .rect(slot_w, slot_depth)       # rectangle in XZ: width=slot_w, height=plate_t
        .cutThruAll()                   # cut through the plate along Y
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996962/gpt_generated.stl")