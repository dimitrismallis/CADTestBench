
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_radius = 20.0
    height = 15.0
    hole_radius = 10.0        # ~half of outer_radius
    channel_width = 6.0       # width of the square channel
    channel_depth = 6.0       # depth of the square channel (into the cylinder wall)

    # --- Step 1: Create the outer cylinder ---
    cylinder = cq.Workplane("XY").circle(outer_radius).extrude(height)

    # --- Step 2: Cut the central hole ---
    cylinder = cylinder.faces(">Z").workplane().circle(hole_radius).cutBlind(-height)

    # --- Step 3: Create the channel ---
    # The channel is a small square notch cut into the outer wall of the cylinder.
    # It is positioned so its inner edge touches the outer surface of the cylinder.
    # Center the channel square at (outer_radius + channel_depth/2, 0) so it
    # overlaps the cylinder wall from the outside inward.
    channel_x = outer_radius - channel_depth / 2.0  # center x of the square, overlapping the wall

    cylinder = (
        cylinder
        .faces(">Z").workplane()
        .center(channel_x, 0)
        .rect(channel_depth, channel_width)
        .cutBlind(-height)
    )

    return cylinder

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00672309/gpt_generated.stl")