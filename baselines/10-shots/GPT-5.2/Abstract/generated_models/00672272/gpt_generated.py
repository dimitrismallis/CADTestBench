
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (in mm) ---
    L = 160.0          # long rectangle length (X)
    W = 30.0           # long rectangle width (Y)
    T = 6.0            # extrusion thickness (Z) - "small amount"

    # Two small "squares" (actually square in XY, but thinner in Z per prompt)
    sq_side = W                    # same width as the rectangle
    sq_len = L / 16.0              # 1/16 length of the long rectangle
    sq_thk = T / 3.0               # 1/3 the extrusion thickness

    # Place the long rectangle centered on origin, extruded upward from Z=0
    base = (
        cq.Workplane("XY")
        .rect(L, W)
        .extrude(T, combine=True)
    )

    # Connect two small blocks to the center of the rectangle's shorter edges (±X ends),
    # centered in Y, sitting on the same base plane (Z=0), but with smaller thickness.
    # Each block extends outward from the end face.
    x_attach = L / 2.0 + sq_len / 2.0

    tabs = (
        cq.Workplane("XY")
        .pushPoints([(x_attach, 0.0), (-x_attach, 0.0)])
        .rect(sq_len, sq_side)
        .extrude(sq_thk, combine=True)
    )

    final_result = base.union(tabs)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00672272/gpt_generated.stl")