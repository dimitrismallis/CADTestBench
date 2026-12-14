
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    base_length = 1.125
    base_width  = 1.5
    base_height = 0.06

    slot_length = 0.3825
    slot_width  = 0.7575
    slot_depth  = 0.03

    # --- Base rectangular object ---
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # --- Slot: centered on top face, negatively extruded ---
    result = (
        base
        .faces(">Z")
        .workplane()
        .rect(slot_length, slot_width)
        .cutBlind(slot_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997580/gpt_generated.stl")