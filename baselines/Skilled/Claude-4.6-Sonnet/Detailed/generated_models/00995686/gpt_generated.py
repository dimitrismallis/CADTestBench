
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_diameter = 0.702675
    wall_thickness = 0.049281
    width = 0.75  # length along the axis

    outer_radius = outer_diameter / 2.0
    inner_radius = outer_radius - wall_thickness

    # --- Create the hollow cylinder (pipe) ---
    # The cylinder extends along the Z axis, centered at origin
    outer_cyl = cq.Workplane("XY").cylinder(width, outer_radius)
    inner_cyl = cq.Workplane("XY").cylinder(width, inner_radius)

    # Subtract inner from outer to get hollow cylinder
    hollow_cyl = outer_cyl.cut(inner_cyl)

    # --- Cut out a sector using a box ---
    # The box has:
    #   - height (Y): outer_diameter
    #   - depth (X): outer_diameter (but only the positive X half to remove a sector)
    #   - width (Z): same as cylinder width
    # We place the box so it removes a portion of the pipe.
    # The box will cover from x=0 to x=outer_diameter (positive X side),
    # and from y=-outer_radius to y=outer_radius (full Y span),
    # centered in Z.

    cut_box = (
        cq.Workplane("XY")
        .box(outer_diameter, outer_diameter, width, centered=True)
        .translate((outer_radius, 0, 0))
    )

    # Perform the cut
    result = hollow_cyl.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00995686/gpt_generated.stl")