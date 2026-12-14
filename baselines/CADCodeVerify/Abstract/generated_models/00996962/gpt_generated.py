import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    height = 90.0
    width = height * 2 / 3  # 60.0
    thickness = 8.0
    slot_width = width * 0.15  # 15% of width

    # Create the plate
    plate = cq.Workplane("XY").rect(width, height).extrude(thickness)

    # Create the slot: full height, centered along width, from bottom to top edge
    slot = (
        plate.faces(">Y")  # Select the front face (XZ plane, Y is up)
        .workplane(centerOption="CenterOfBoundBox")
        .center(0, 0)
        .rect(slot_width, height)
        .cutBlind(-thickness)  # Cut through the plate
    )

    return slot

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996962/gpt_generated.stl')