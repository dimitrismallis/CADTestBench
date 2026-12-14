
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_height = 0.6
    cyl_diameter = 1.498046
    cyl_radius = cyl_diameter / 2.0  # ~0.749023

    hole_diameter = 0.748126
    hole_radius = hole_diameter / 2.0  # ~0.374063

    channel_length = 0.188827
    channel_width = cyl_radius          # half the diameter ~0.749023
    channel_depth = cyl_height          # same as cylinder height = 0.6

    padding = 0.142454  # small padding from the edge of the cylinder

    # --- Build the main cylinder ---
    result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # --- Cut the central hole through the cylinder ---
    result = (
        result
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutThruAll()
    )

    # --- Attach the rectangular channel ---
    # The channel is attached to the outer edge of the cylinder.
    # Position: the channel sits at the outer rim, offset by padding from the edge.
    # The channel center in X is at: cyl_radius - padding - channel_length/2
    # (so the channel starts at cyl_radius - padding - channel_length and ends at cyl_radius - padding)
    # The channel is centered in Y with width = channel_width

    channel_x_center = cyl_radius - padding - channel_length / 2.0

    channel = (
        cq.Workplane("XY")
        .box(channel_length, channel_width, channel_depth, centered=(True, True, True))
        .translate((channel_x_center, 0, 0))
    )

    # Union the channel with the main cylinder
    result = result.union(channel)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00672309/gpt_generated.stl")