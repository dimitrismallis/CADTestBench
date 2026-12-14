
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_len = 60.0
    outer_wid = 40.0
    outer_h   = 8.0

    slot_len  = outer_len * 0.5
    slot_wid  = outer_wid * 0.5
    slot_depth = 4.0  # smaller than outer_h to make a pocket/slot

    # --- Base solid: rectangle sketch extruded up ---
    base = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .extrude(outer_h)
    )

    # --- Slot: centered smaller rectangle, cut down from the top face ---
    final_result = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(slot_len, slot_wid)
        .cutBlind(-slot_depth)  # negative = cut downward into the part
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997580/gpt_generated.stl")