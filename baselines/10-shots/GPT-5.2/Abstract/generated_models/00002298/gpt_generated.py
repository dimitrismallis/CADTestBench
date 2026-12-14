
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base rectangle
    base_len = 100.0   # X direction
    base_ht  = 50.0    # Y direction
    base_thk = 5.0     # Z extrusion (slight)

    # Cut-out rectangle
    cut_len = 30.0
    cut_ht  = 15.0
    cut_depth = base_thk + 1.0  # ensure through-cut

    # Positioning:
    # - "midpoint of its length" => centered in X (x = 0)
    # - "slightly above the midpoint of its height" => y = +offset
    y_offset = base_ht * 0.10   # 10% of height above center

    # --- Build base solid ---
    result = (
        cq.Workplane("XY")
        .rect(base_len, base_ht)
        .extrude(base_thk)
    )

    # --- Cut-out ---
    # Create the cut profile on the top face and cut down through the part
    result = (
        result
        .faces(">Z").workplane()
        .center(0.0, y_offset)
        .rect(cut_len, cut_ht)
        .cutBlind(-cut_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00002298/gpt_generated.stl")