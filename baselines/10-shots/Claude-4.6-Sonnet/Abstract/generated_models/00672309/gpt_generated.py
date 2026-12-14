
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0      # Outer radius of the cylinder
    inner_radius = 10.0      # Inner radius (hole), about half of outer
    height = 15.0            # Height of the cylinder
    channel_size = 6.0       # Size of the square channel

    # Create the main cylinder
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Cut the central hole through the cylinder
    result = (
        result
        .faces(">Z").workplane()
        .circle(inner_radius)
        .cutThruAll()
    )

    # Create the channel: a small square on the outer edge, cut through the height
    # The square is centered at the outer edge of the cylinder (at x = outer_radius)
    # so it straddles the edge, creating a channel/slot
    result = (
        result
        .faces(">Z").workplane()
        .center(outer_radius, 0)          # Move to the outer edge
        .rect(channel_size, channel_size) # Draw a small square
        .cutThruAll()                     # Cut through the full height
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672309/gpt_generated.stl")