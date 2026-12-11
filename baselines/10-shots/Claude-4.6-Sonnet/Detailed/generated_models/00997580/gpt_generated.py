
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangular object
    length = 1.125
    width = 1.5
    height = 0.06

    # Slot dimensions
    slot_length = 0.3825
    slot_width = 0.7575
    slot_depth = 0.03

    # Create the base box
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
        .faces(">Z").workplane()
        .rect(slot_length, slot_width)
        .cutBlind(slot_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00997580/gpt_generated.stl")