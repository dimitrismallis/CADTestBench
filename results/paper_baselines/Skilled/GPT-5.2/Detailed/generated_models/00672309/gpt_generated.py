
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    h = 0.6
    cyl_d = 1.498046
    cyl_r = cyl_d / 2.0

    hole_d = 0.748126

    chan_len = 0.188827
    chan_w = cyl_d / 2.0          # approximately half the cylinder diameter
    pad = 0.142454                # padding from the cylinder outer edge

    # --- Base cylinder ---
    base = cq.Workplane("XY").cylinder(h, cyl_r)

    # --- Through hole ---
    base = base.faces(">Z").workplane(centerOption="CenterOfMass").hole(hole_d)

    # --- Rectangular channel attached to outer edge ---
    # Make a rectangular prism (depth = cylinder height) and union it to the side.
    # Place it so its inner face is offset from the cylinder outer surface by `pad`.
    # Channel extends outward in +X direction.
    x_center = cyl_r + pad + chan_len / 2.0
    channel = (
        cq.Workplane("XY")
        .center(x_center, 0)
        .box(chan_len, chan_w, h, centered=True)
    )

    final_result = base.union(channel)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00672309/gpt_generated.stl")