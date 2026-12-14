
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 0.078575 / 2
    inner_radius = 0.058318 / 2
    height = 0.75
    cut_radius = 0.078654 / 2

    # Create the hollow cylinder
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create a semi-circular cutting tool
    # The semi-circle will be used to cut from the middle of the cylinder
    # We create it in the XZ plane so it cuts through the cylinder radially
    mid_z = height / 2

    # Create a semi-circular profile to cut from the middle
    # The cut is oriented so it slices through the cylinder at its midpoint
    cut_shape = (
        cq.Workplane("XZ")
        .workplane(offset=-outer_radius * 2)
        .move(0, mid_z)
        .circle(cut_radius)
        .extrude(outer_radius * 4)
    )

    # Create a box to keep only the semi-circle (upper half)
    # We'll intersect the cylinder with a half-space to get the semi-circular cut
    # Build the semi-circular cutter: a full cylinder then intersect with a half-box
    semi_cut_full = (
        cq.Workplane("XZ")
        .workplane(offset=-outer_radius * 2)
        .move(0, mid_z)
        .circle(cut_radius)
        .extrude(outer_radius * 4)
    )

    # Half-space box to make it semi-circular (keep only x >= 0 side)
    half_box = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .box(outer_radius * 4, outer_radius * 4, height * 2, centered=True)
        .translate((outer_radius * 2, 0, mid_z))
    )

    semi_cutter = semi_cut_full.intersect(half_box)

    # Cut the semi-circular shape from the hollow cylinder
    result = hollow_cylinder.cut(semi_cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520402/gpt_generated.stl")