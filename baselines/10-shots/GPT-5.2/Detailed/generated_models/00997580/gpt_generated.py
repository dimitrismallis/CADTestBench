
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    base_len = 1.125
    base_wid = 1.5
    base_h = 0.06

    slot_len = 0.3825
    slot_wid = 0.7575
    slot_depth = 0.03  # must be < base_h

    # Base: sketch rectangle on XY and extrude up
    base = (
        cq.Workplane("XY")
        .rect(base_len, base_wid)
        .extrude(base_h)
    )

    # Slot: sketch centered rectangle on the top face and cut downwards
    result = (
        base
        .faces(">Z").workplane()
        .rect(slot_len, slot_wid)
        .cutBlind(-slot_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997580/gpt_generated.stl")