
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_width = 80.0      # width of the lower step in the side profile (X)
    base_height = 20.0     # height of the lower step in the side profile (Z)
    top_width = 50.0       # width of the upper step in the side profile (X)
    top_height = 15.0      # height of the upper step in the side profile (Z)
    extrude_depth = 60.0   # extrusion depth (Y)

    # Build a connected 2D side profile in the XZ plane:
    # - Base rectangle from (0,0) to (base_width, base_height)
    # - Top rectangle centered on the base, sitting on top of it
    x0 = 0.0
    x1 = base_width
    z0 = 0.0
    z1 = base_height

    top_x0 = (base_width - top_width) / 2.0
    top_x1 = top_x0 + top_width
    top_z0 = base_height
    top_z1 = base_height + top_height

    # Outline points (counter-clockwise) for the union of the two rectangles
    pts = [
        (x0, z0),
        (x1, z0),
        (x1, z1),
        (top_x1, z1),
        (top_x1, top_z1),
        (top_x0, top_z1),
        (top_x0, z1),
        (x0, z1),
    ]

    result = (
        cq.Workplane("XZ")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)  # extrudes along +Y from the XZ sketch plane
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00671873/gpt_generated.stl")