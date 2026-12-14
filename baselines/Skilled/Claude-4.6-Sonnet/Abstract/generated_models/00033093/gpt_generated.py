
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 100.0   # mm, along X
    plate_width  =  60.0   # mm, along Y
    plate_height =   8.0   # mm, thickness

    hole_diameter =  8.0   # mm
    hole_offset_x = 20.0   # mm, distance from centre along X (symmetric)
    hole_offset_y =  8.0   # mm, slight offset from centreline along Y

    # --- Base plate ---
    plate = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)   # 2-D sketch
        .extrude(plate_height)             # extrude to full thickness
    )

    # --- Cut two symmetric holes ---
    # Both holes share the same Y offset from the centreline.
    # They are placed symmetrically about the Y-axis (±hole_offset_x).
    result = (
        plate
        .faces(">Z")                       # work on the top face
        .workplane()
        # Push the two hole centres onto the stack
        .pushPoints([
            ( hole_offset_x,  hole_offset_y),   # right hole, above centreline
            (-hole_offset_x,  hole_offset_y),   # left  hole, above centreline
        ])
        .hole(hole_diameter)               # cut through the full thickness
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00033093/gpt_generated.stl")