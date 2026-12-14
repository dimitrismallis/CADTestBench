
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    width = 20.0          # width of the rectangle
    length = 100.0        # length ≈ 5× width
    height = 10.0         # extrusion height of the rectangle

    cyl_radius = width / 3.0    # ≈ 1/3 of the width
    cyl_height = height * 2.0   # cylinder taller than the base for visibility

    # Small offset from the edge so the cylinder sits "very close" to the edge
    edge_offset = cyl_radius + 1.0  # just enough clearance so it doesn't clip

    # --- Base extruded rectangle (centered at origin) ---
    base = cq.Workplane("XY").rect(length, width).extrude(height)

    # --- Cylinder placed near one short end (at +X side), centered in Y ---
    # The short end is at x = +length/2
    # Place cylinder center at x = length/2 - edge_offset, y = 0
    cyl_x = length / 2.0 - edge_offset
    cyl_y = 0.0

    cylinder = (
        cq.Workplane("XY")
        .center(cyl_x, cyl_y)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Combine base and cylinder ---
    final_result = base.union(cylinder)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00009998/gpt_generated.stl")