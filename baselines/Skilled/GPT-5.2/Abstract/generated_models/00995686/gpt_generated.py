
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    outer_radius = 20.0
    wall_thickness = 3.0
    height = 50.0

    # Sector to remove (in degrees). Example: remove a 90° "slice"
    cut_angle = 90.0

    inner_radius = outer_radius - wall_thickness
    if inner_radius <= 0:
        raise ValueError("wall_thickness must be smaller than outer_radius")

    # --- Base: hollow cylinder (pipe) ---
    pipe = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # --- Cut: remove an angular sector through the full height ---
    # Build a "pie-slice" solid that spans the full outer radius and height,
    # then subtract it from the pipe.
    a = math.radians(cut_angle) / 2.0
    r = outer_radius * 1.2  # slightly oversized to guarantee full cut

    # 2D wedge profile on XY, then extrude to full height
    wedge = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(r * math.cos(-a), r * math.sin(-a))
        .threePointArc((r, 0), (r * math.cos(a), r * math.sin(a)))
        .close()
        .extrude(height)
    )

    final_result = pipe.cut(wedge)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00995686/gpt_generated.stl")