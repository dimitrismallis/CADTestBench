
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    big_d = 60.0
    big_h = 30.0

    small_d = 50.0          # slightly smaller diameter
    small_h = 60.0          # larger height
    # Connected to the center of the big cylinder's base (bottom face)

    # --- Build ---
    big_cyl = cq.Workplane("XY").circle(big_d / 2.0).extrude(big_h)

    # Place the second cylinder so its bottom sits on the big cylinder's base (Z=0),
    # centered on the same axis.
    small_cyl = cq.Workplane("XY").circle(small_d / 2.0).extrude(small_h)

    final_result = big_cyl.union(small_cyl)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00005161/gpt_generated.stl")