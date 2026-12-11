
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Triangle vertices in the XY plane (mm)
    pts = [(0, 0), (60, 0), (20, 40)]
    height = 20.0

    final_result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(height)
    )
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00001977/gpt_generated.stl")