
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Your CAD generation code goes here ---
    # Rectangle proportions: length ~ 5x width
    width = 30.0
    length = 5.0 * width
    thickness = 8.0

    # Cylinder: radius ~ 1/3 of rectangle width
    cyl_r = width / 3.0
    cyl_h = thickness  # same height as the base for a clean union

    # Place cylinder on one side (near +X edge) and very close to the edge
    edge_clearance = 0.5  # small gap from the rectangle edge
    cyl_center_x = (length / 2.0) - edge_clearance - cyl_r
    cyl_center_y = 0.0

    base = cq.Workplane("XY").box(length, width, thickness)

    cylinder = (
        cq.Workplane("XY")
        .center(cyl_center_x, cyl_center_y)
        .circle(cyl_r)
        .extrude(cyl_h)
        .translate((0, 0, -thickness / 2.0))  # align with base (box is centered on Z)
    )

    final_result = base.union(cylinder)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00009998/gpt_generated.stl")