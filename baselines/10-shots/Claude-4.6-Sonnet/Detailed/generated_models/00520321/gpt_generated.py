
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions of the rectangular prism (base block)
    length = 1.23418
    width = 0.617188
    height = 0.75

    # Cylinder dimensions
    cyl_height = 0.140625
    cyl_diameter = 0.380469
    cyl_radius = cyl_diameter / 2

    # Padding from edges along the length
    padding = 0.118359

    # The cylinders are positioned symmetrically along the length axis
    # with padding from the edges of the length
    # Center of each cylinder along X (length direction):
    # From edge: padding + cyl_radius... but let's interpret as center positions
    # spaced symmetrically: x = ±(length/2 - padding - cyl_radius)
    # Actually, "spaced apart by a distance that includes padding of 0.118359 from edges"
    # means the cylinder centers are at padding + cyl_radius from each end
    # But let's place them symmetrically: x_offset = length/2 - padding - cyl_radius

    x_offset = length / 2 - padding - cyl_radius

    # Cylinders are at the bottom of the prism, connected at its center (y=0, z=-height/2)
    # The cylinders hang below the prism (studs on bottom? or connected at bottom face)
    # "positioned symmetrically at the bottom of the rectangular prism, connected at its center"
    # Cylinders extend downward from the bottom face

    # Create the base rectangular prism
    base = cq.Workplane("XY").box(length, width, height)

    # Bottom face is at z = -height/2
    # Cylinders extend downward from z = -height/2 to z = -height/2 - cyl_height
    # Center of cylinders in Z: -height/2 - cyl_height/2

    cyl_z = -height / 2 - cyl_height / 2

    # Create first cylinder (positive x side)
    cyl1 = (
        cq.Workplane("XY")
        .center(x_offset, 0)
        .workplane(offset=cyl_z)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Create second cylinder (negative x side)
    cyl2 = (
        cq.Workplane("XY")
        .center(-x_offset, 0)
        .workplane(offset=cyl_z)
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Combine all parts
    result = base.union(cyl1).union(cyl2)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520321/gpt_generated.stl")