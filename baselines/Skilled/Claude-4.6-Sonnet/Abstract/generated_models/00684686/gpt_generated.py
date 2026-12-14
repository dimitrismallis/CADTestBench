
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 80.0
    plate_width  = 60.0
    plate_height = 8.0

    # Inner rectangle is ~1/4 the area of the outer rectangle
    hole_length  = plate_length / 2.0   # half in each dimension → 1/4 area
    hole_width   = plate_width  / 2.0

    # Small gap between the bottom of the hole and the bottom of the plate
    bottom_gap   = 4.0

    # How deep the hole goes (cut from top, leaving bottom_gap at the base)
    hole_depth   = plate_height - bottom_gap

    # Offset of the hole rectangle centre from the plate centre
    # We want the hole centred horizontally (X) but shifted downward (−Y)
    # so its bottom edge sits `bottom_gap` above the plate's bottom edge.
    #
    # Plate bottom edge in local Y:  -plate_width / 2
    # Hole bottom edge target:        -plate_width / 2 + bottom_gap
    # Hole centre Y:                  -plate_width / 2 + bottom_gap + hole_width / 2
    hole_center_y = -plate_width / 2.0 + bottom_gap + hole_width / 2.0

    # --- Build the plate ---
    result = (
        cq.Workplane("XY")
        # 1. Outer rectangular plate
        .rect(plate_length, plate_width)
        .extrude(plate_height)

        # 2. Select the top face and create a workplane there
        .faces(">Z")
        .workplane()

        # 3. Position the inner rectangle (offset in Y so it sits near the bottom)
        .center(0, hole_center_y)
        .rect(hole_length, hole_width)

        # 4. Cut downward through the plate (leaving the bottom_gap intact)
        .cutBlind(hole_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00684686/gpt_generated.stl")