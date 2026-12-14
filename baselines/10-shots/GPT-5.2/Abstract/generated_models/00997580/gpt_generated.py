
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    outer_len = 80.0
    outer_wid = 50.0
    outer_extrude = 8.0

    # Slot is about half-size and cut less deep than the outer extrusion
    slot_len = outer_len * 0.5
    slot_wid = outer_wid * 0.5
    slot_depth = 4.0  # smaller than outer_extrude to leave a bottom

    # --- Build outer block ---
    result = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .extrude(outer_extrude)
    )

    # --- Cut centered slot from the top face, not all the way through ---
    result = (
        result
        .faces(">Z").workplane()
        .rect(slot_len, slot_wid)
        .cutBlind(-slot_depth)  # negative extrusion (downwards) to form a pocket/slot
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00997580/gpt_generated.stl")