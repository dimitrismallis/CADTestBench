
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_width  = 40.0   # width of the plate (X direction)
    plate_height = 60.0   # height of the plate (Y direction), ~3/2 of width
    plate_depth  = 15.0   # depth/thickness of the plate (Z direction, extrusion)

    slot_width   = 8.0    # width of the slotted groove (X direction)
    slot_depth   = 10.0   # how deep the slot cuts into the plate (Z direction)

    # --- Step 1: Create the rectangular plate ---
    # Sketch a rectangle on XY plane: width (X) is ~2/3 of height (Y)
    # Extrude in Z direction to get the plate
    plate = (
        cq.Workplane("XY")
        .rect(plate_width, plate_height)
        .extrude(plate_depth)
    )

    # --- Step 2: Create the slotted groove on the front face ---
    # The front face is at minimum Y (the face facing -Y direction)
    # The slot runs from bottom (Z=0) to top (Z=plate_depth) through the centerline
    # We sketch a small rectangle centered on the front face and cut into the plate

    result = (
        plate
        .faces("<Y")           # select the front face (minimum Y face)
        .workplane()           # set workplane on the front face
        # The slot is centered horizontally (X=0) and spans full height (Z direction)
        # On the front face workplane: horizontal axis = X, vertical axis = Z
        .center(0, 0)          # center at the face origin
        .rect(slot_width, plate_depth)   # slot rectangle: width in X, height spans Z (full depth)
        .cutBlind(slot_depth)  # cut into the plate along -Y direction
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00996962/gpt_generated.stl")