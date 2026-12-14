
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    base_len = 1.125
    base_wid = 1.5
    base_h   = 0.06

    slot_len = 0.3825
    slot_wid = 0.7575
    slot_dep = 0.03  # must be < base_h

    # --- Base solid: sketch rectangle on XY and extrude up ---
    base = (
        cq.Workplane("XY")
        .rect(base_len, base_wid)
        .extrude(base_h)
    )

    # --- Slot: sketch on top face and cut down (negative extrude) ---
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(slot_len, slot_wid)
        .cutBlind(-slot_dep)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00997580/gpt_generated.stl")