
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    plate_len = 80.0
    plate_wid = 50.0
    plate_thk = 4.0

    # Inner rectangular hole ~ 1/4 area of outer (half length & half width)
    hole_len = plate_len * 0.5
    hole_wid = plate_wid * 0.5

    # Small space from bottom edge of plate to bottom edge of hole
    bottom_margin = 5.0

    # Compute hole center Y so its bottom edge is bottom_margin above plate bottom edge
    # Plate spans Y in [-plate_wid/2, +plate_wid/2]
    hole_center_y = (-plate_wid / 2.0) + bottom_margin + (hole_wid / 2.0)

    # --- Build plate (sketch rectangle, extrude slightly) ---
    plate = cq.Workplane("XY").rect(plate_len, plate_wid).extrude(plate_thk)

    # --- Cut rectangular hole from the bottom face (negative extrude / cutBlind) ---
    final_result = (
        plate
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .center(0, hole_center_y)
        .rect(hole_len, hole_wid)
        .cutBlind(plate_thk)  # cut upward from bottom face through the plate thickness
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00684686/gpt_generated.stl")