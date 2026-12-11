
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    width = 30.0
    length = 5.0 * width          # ~5x width
    thickness = 8.0

    cyl_radius = width / 3.0      # ~1/3 of rectangle width
    cyl_height = thickness        # same height as the base
    edge_clearance = 0.5          # "very close" to the edge

    # --- Base: extruded rectangle ---
    base = cq.Workplane("XY").rect(length, width).extrude(thickness)

    # --- Cylinder: placed on one long side, near the edge, on top of the base ---
    # Put cylinder center near the +Y edge of the top face.
    cyl_center_y = (width / 2.0) - cyl_radius - edge_clearance

    cylinder = (
        cq.Workplane("XY")
        .center(0, cyl_center_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
        .translate((0, 0, thickness))  # sit on top of the base
    )

    final_result = base.union(cylinder)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00009998/gpt_generated.stl")