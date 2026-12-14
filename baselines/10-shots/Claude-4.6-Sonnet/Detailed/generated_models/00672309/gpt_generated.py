
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Cylinder dimensions
    height = 0.6
    outer_diameter = 1.498046
    outer_radius = outer_diameter / 2  # ~0.749023

    # Hole dimensions
    hole_diameter = 0.748126
    hole_radius = hole_diameter / 2  # ~0.374063

    # Channel dimensions
    channel_length = 0.188827
    channel_width = outer_radius  # approximately half the diameter
    channel_depth = height

    # Small padding from the edge of the cylinder
    padding = 0.142454

    # Create the main cylinder
    cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Create the central hole
    cylinder = (
        cylinder
        .faces(">Z").workplane()
        .hole(hole_diameter)
    )

    # Create the rectangular channel attached to the outer edge
    # The channel is positioned at the outer edge of the cylinder
    # Channel center X position: outer_radius + padding + channel_length/2
    channel_x = outer_radius + padding + channel_length / 2

    channel = (
        cq.Workplane("XY")
        .center(channel_x, 0)
        .box(channel_length, channel_width, channel_depth, centered=True)
    )

    # Union the channel with the cylinder
    result = cylinder.union(channel)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672309/gpt_generated.stl")