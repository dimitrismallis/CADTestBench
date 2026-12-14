
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (convert meters to millimeters) ---
    outer_len = 0.06 * 1000.0   # mm
    outer_wid = 0.06 * 1000.0   # mm
    height    = 0.75 * 1000.0   # mm
    pad       = 0.0045 * 1000.0 # mm (wall thickness)

    inner_len = outer_len - 2.0 * pad
    inner_wid = outer_wid - 2.0 * pad
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Padding is too large; inner dimensions became non-positive.")

    # --- Model: rectangular tube (pipe) ---
    # Create outer solid, then cut inner void through all
    final_result = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .extrude(height)
        .faces(">Z").workplane()
        .rect(inner_len, inner_wid)
        .cutThruAll()
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670259/gpt_generated.stl")