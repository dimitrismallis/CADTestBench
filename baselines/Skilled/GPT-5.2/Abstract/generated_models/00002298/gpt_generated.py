
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    base_len = 80.0   # X direction
    base_wid = 40.0   # Y direction
    base_thk = 4.0    # slight extrusion in +Z

    cut_len = 30.0
    cut_wid = 12.0
    cut_depth = base_thk + 1.0  # ensure it cuts through

    # Cutout placement:
    # - midpoint of length => x = 0 (since base is centered)
    # - slightly above midpoint of height (Y) => small +Y offset
    y_offset = base_wid * 0.10   # "slightly above" center

    # --- Model ---
    base = cq.Workplane("XY").rect(base_len, base_wid).extrude(base_thk)

    final_result = (
        base
        .faces(">Z").workplane()
        .center(0.0, y_offset)
        .rect(cut_len, cut_wid)
        .cutBlind(-cut_depth)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00002298/gpt_generated.stl")