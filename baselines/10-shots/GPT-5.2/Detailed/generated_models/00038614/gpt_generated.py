
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    outer_len = 1.5
    outer_wid = 1.5
    pad = 0.17649
    height = 0.00265

    inner_len = outer_len - 2 * pad
    inner_wid = outer_wid - 2 * pad
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Inside padding is too large; inner dimensions must be positive.")

    final_result = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .rect(inner_len, inner_wid)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00038614/gpt_generated.stl")