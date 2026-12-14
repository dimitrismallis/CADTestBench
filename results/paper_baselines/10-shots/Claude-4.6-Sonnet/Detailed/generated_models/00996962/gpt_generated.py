
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    plate_length = 1.5
    plate_width = 1.37143
    plate_height = 0.078171

    # Slot dimensions
    slot_length = 0.085714
    slot_height = plate_height  # spans entire height

    # Slot position: starts at 0.685714 from left edge
    # Plate is centered at origin, so left edge is at -plate_length/2 = -0.75
    # Slot start x = -0.75 + 0.685714 = -0.064286
    # Slot center x = slot_start + slot_length/2 = -0.064286 + 0.042857 = -0.021429
    slot_start_x = -plate_length / 2 + 0.685714
    slot_center_x = slot_start_x + slot_length / 2

    # Create the base rectangular plate
    plate = (
        cq.Workplane("XY")
        .box(plate_length, plate_width, plate_height)
    )

    # Create the slot - a box to subtract
    # The slot runs through the full width (Y direction) of the plate
    # centered at slot_center_x in X, centered in Y, centered in Z
    slot = (
        cq.Workplane("XY")
        .center(slot_center_x, 0)
        .box(slot_length, plate_width, slot_height)
    )

    # Subtract the slot from the plate
    result = plate.cut(slot)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996962/gpt_generated.stl")