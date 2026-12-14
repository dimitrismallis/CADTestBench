
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.23418
    width = 0.617188       # half the length
    height = 0.75

    cyl_height = 0.140625
    cyl_diameter = 0.380469
    cyl_radius = cyl_diameter / 2.0

    padding = 0.118359     # padding from edges along the length

    # The cylinders are positioned symmetrically along the length axis.
    # Each cylinder center is at: padding + cyl_radius from each end of the length.
    # x position from center of the prism:
    # left cylinder:  x = -(length/2 - padding - cyl_radius)
    # right cylinder: x = +(length/2 - padding - cyl_radius)
    x_offset = length / 2.0 - padding - cyl_radius

    # Cylinders are centered along the width (y=0) and connected at the bottom of the prism.
    # The prism bottom is at z = -height/2 (since box is centered).
    # Cylinders hang below the prism, so their top face is at z = -height/2
    # and they extend downward: z_center = -height/2 - cyl_height/2
    z_cyl_center = -height / 2.0 - cyl_height / 2.0

    # --- Build the rectangular prism ---
    prism = cq.Workplane("XY").box(length, width, height)

    # --- Build and position the two cylinders ---
    # Cylinder 1 (left)
    cyl1 = (
        cq.Workplane("XY")
        .center(-x_offset, 0)
        .workplane(offset=z_cyl_center)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Cylinder 2 (right)
    cyl2 = (
        cq.Workplane("XY")
        .center(x_offset, 0)
        .workplane(offset=z_cyl_center)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # --- Combine all parts ---
    final_result = prism.union(cyl1).union(cyl2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520321/gpt_generated.stl")