import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    cyl_height = 0.6
    cyl_diam = 1.498046
    cyl_radius = cyl_diam / 2
    hole_diam = 0.748126
    hole_radius = hole_diam / 2

    channel_length = 0.188827
    channel_width = cyl_diam / 2
    channel_depth = cyl_height
    channel_padding = 0.142454

    # Add a visible gap between the channel and the cylinder
    visible_gap = 0.05  # Adjusted for a visible gap

    # Main cylinder
    result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # Central hole
    result = result.faces(">Z").workplane().hole(hole_diam)

    # Channel position: 
    # The channel's inner face is channel_padding + visible_gap away from the cylinder's outer edge.
    # So, the center of the channel is at:
    # x = cyl_radius + channel_padding + visible_gap + (channel_length / 2)
    # y = 0 (aligned with X axis)
    channel_center_x = cyl_radius + channel_padding + visible_gap + (channel_length / 2)
    channel_center_y = 0

    # Create the channel as a box
    channel = (
        cq.Workplane("XY")
        .center(channel_center_x, channel_center_y)
        .box(channel_length, channel_width, channel_depth, centered=(True, True, False))
    )

    # Move the channel so its bottom aligns with the bottom of the cylinder (z=0)
    channel = channel.translate((0, 0, 0))

    # Do NOT union the channel to the main body; keep it as a separate part with a visible gap
    result = result.add(channel)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00672309/gpt_generated.stl')