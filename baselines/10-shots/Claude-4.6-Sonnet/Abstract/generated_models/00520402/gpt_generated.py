
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0
    inner_radius = 14.0
    height = 120.0
    notch_radius = 16.0   # semi-circle cut radius (fits between inner and outer)
    notch_depth = outer_radius  # how deep the notch cuts into the cylinder

    # Create the hollow cylinder (tube)
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create a semi-circular cutting tool positioned at the mid-height of the cylinder
    # The semi-circle lies in the XZ plane, cutting from one side into the cylinder
    mid_z = height / 2.0

    # Build the semi-circular cutter as a half-disk extruded along Y
    # We'll create it in the XY plane and rotate/position it appropriately
    cutter = (
        cq.Workplane("XZ")
        .workplane(offset=-notch_depth)          # start behind the cylinder
        .move(0, mid_z)                          # center at mid-height
        .circle(notch_radius)                    # full circle profile
        .extrude(notch_depth)                    # extrude halfway through (positive Y side)
    )

    # Use a box to keep only the half that cuts into the cylinder (semi-circle)
    # We clip the cutter to only the +Y half
    clip_box = (
        cq.Workplane("XY")
        .box(outer_radius * 4, outer_radius * 2, height * 2, centered=True)
        .translate((0, outer_radius, 0))
    )

    semi_cutter = cutter.intersect(clip_box)

    # Subtract the semi-circular notch from the hollow cylinder
    result = hollow_cylinder.cut(semi_cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520402/gpt_generated.stl")