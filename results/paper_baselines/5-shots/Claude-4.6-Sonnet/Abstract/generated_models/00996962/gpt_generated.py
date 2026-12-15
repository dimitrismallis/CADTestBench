
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    plate_width = 40    # X dimension
    plate_height = 60   # Y dimension (height is 3/2 of width, so width is 2/3 of height)
    plate_depth = 10    # Z extrusion depth

    # Slot dimensions
    slot_width = 8      # narrow slot width (X dimension)
    slot_height = plate_height  # runs full height from bottom to top

    # Create the rectangular plate by extruding in Z
    plate = (
        cq.Workplane("XY")
        .rect(plate_width, plate_height)
        .extrude(plate_depth)
    )

    # The front face of the plate is at Y = -plate_height/2
    # We sketch the slot rectangle on the front face (XZ plane at front)
    # The slot runs from bottom (Z=0) to top (Z=plate_depth) of the plate
    # and is centered horizontally (X=0)

    # Work on the front face (minimum Y face)
    result = (
        plate
        .faces("<Y")           # select the front face
        .workplane()           # create workplane on front face
        .rect(slot_width, plate_depth)   # small rectangle: width in X, height in Z
        .cutBlind(-plate_height)         # cut through the full depth (into the plate along Y)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00996962/gpt_generated.stl")