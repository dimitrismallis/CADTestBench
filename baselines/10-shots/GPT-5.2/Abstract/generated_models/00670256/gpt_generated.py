
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Short rectangular pipe (hollow rectangular tube)
    outer_len = 60.0   # X length (mm)
    outer_wid = 30.0   # Y width (mm)
    height = 20.0      # Z height (mm)
    wall = 3.0         # wall thickness (mm)

    inner_len = outer_len - 2 * wall
    inner_wid = outer_wid - 2 * wall
    if inner_len <= 0 or inner_wid <= 0:
        raise ValueError("Wall thickness too large for given outer dimensions.")

    final_result = (
        cq.Workplane("XY")
        .rect(outer_len, outer_wid)
        .rect(inner_len, inner_wid)
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00670256/gpt_generated.stl")