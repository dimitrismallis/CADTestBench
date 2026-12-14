
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_radius = 5.0        # cylinder radius (mm)
    cyl_height = 100.0      # cylinder height (long and thin)

    hole_diameter = 8.0     # hole diameter (slightly smaller than cylinder diameter of 10mm)
    hole_radius = hole_diameter / 2.0

    # Vertical positions of holes along the cylinder
    top_hole_z    = cyl_height * 0.45   # near the top (relative to center, cylinder centered at z=0)
    bottom_hole_z1 = -cyl_height * 0.45  # near the bottom
    bottom_hole_z2 = -cyl_height * 0.38  # slightly closer to center than the first bottom hole

    # --- Build the cylinder ---
    result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # --- Cut the top hole (through X axis) ---
    result = (
        result
        .workplane(offset=top_hole_z, origin=(0, 0, 0))
        .center(0, 0)
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Cut the first bottom hole (near the very bottom) ---
    result = (
        result
        .transformed(offset=cq.Vector(0, 0, bottom_hole_z1))
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Cut the second bottom hole (slightly closer to center) ---
    result = (
        result
        .transformed(offset=cq.Vector(0, 0, bottom_hole_z2))
        .circle(hole_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521230/gpt_generated.stl")