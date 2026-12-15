
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    side_len = 1.47802
    hex_height = 0.5

    cyl_diam = 1.2
    cyl_height = 0.25  # half the height of the hexagon (0.5 / 2)

    # Regular hexagon defined by side length:
    # circumradius R = s (for a regular hexagon)
    R = side_len

    hex_prism = (
        cq.Workplane("XY")
        .polygon(6, 2 * R)   # polygon takes circumscribed diameter
        .extrude(hex_height)
    )

    cyl = (
        cq.Workplane("XY")
        .circle(cyl_diam / 2.0)
        .extrude(cyl_height)
        .translate((0, 0, hex_height))  # place on top of the hexagon
    )

    final_result = hex_prism.union(cyl)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00980651/gpt_generated.stl")