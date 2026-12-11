
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    d1 = 80.0          # diameter of main (large) cylinder
    h1 = 160.0         # height of main (long) cylinder

    d2 = d1 / 4.0      # 1/4 diameter of first
    h2 = h1 / 8.0      # 1/8 height of first

    d3 = d2 / 2.0      # 1/2 diameter of second
    h3 = h2 * 2.0      # twice height of second

    # Placement: second cylinder on the +Z base of the first, offset slightly in -Y
    # "slightly below the center" interpreted as a small negative Y offset.
    offset_y = -d1 * 0.15

    # --- Build main cylinder (centered on origin, axis along +Z) ---
    main = cq.Workplane("XY").cylinder(h1, d1 / 2.0)

    # --- Second cylinder protruding from the +Z base, offset in Y ---
    second = (
        cq.Workplane("XY", origin=(0, offset_y, h1 / 2.0))
        .cylinder(h2, d2 / 2.0, centered=(True, True, False))  # base at z = h1/2, extrude +Z
    )

    # --- Third cylinder: concentric with second, protruding outward from it (further +Z) ---
    third = (
        cq.Workplane("XY", origin=(0, offset_y, h1 / 2.0 + h2))
        .cylinder(h3, d3 / 2.0, centered=(True, True, False))  # base at top of second
    )

    final_result = main.union(second).union(third)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00670268/gpt_generated.stl")