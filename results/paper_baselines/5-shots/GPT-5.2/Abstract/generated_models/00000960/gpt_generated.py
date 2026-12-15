
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    w1, h1 = 100.0, 60.0   # main rectangle size
    w2, h2 = 40.0, 25.0    # smaller rectangle size

    # Main rectangle centered at origin
    main = cq.Workplane("XY").rect(w1, h1)

    # Smaller rectangle:
    # - left edge touches main rectangle's right edge (x = +w1/2)
    # - starts halfway up the main rectangle (y = 0), so its bottom is at y=0
    #   => center y = h2/2
    # - its center x is at w1/2 + w2/2
    x2 = (w1 / 2.0) + (w2 / 2.0)
    y2 = (h2 / 2.0)

    small = cq.Workplane("XY").center(x2, y2).rect(w2, h2)

    # Combine into one 2D wire (still a Workplane object)
    final_result = main.union(small)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00000960/gpt_generated.stl")