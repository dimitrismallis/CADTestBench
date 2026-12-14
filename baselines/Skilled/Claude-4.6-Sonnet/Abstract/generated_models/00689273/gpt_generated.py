
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_radius = 15.0
    cyl_height = 10.0

    block_width = 6.0        # narrow dimension (radial direction)
    block_height = 4.0       # very short
    block_length = 40.0      # longer than the cylinder diameter (2*15=30)

    # --- Build the cylinder (lying on its side along Y axis so the curved surface faces up) ---
    # We want the cylinder axis along Z, and the mouthpiece block to extrude outward from
    # the top of the curved surface.

    # Create the main cylinder with axis along Z
    whistle_body = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # --- Mouthpiece block ---
    # The block sits on top of the curved surface at the topmost point (x=0, y=cyl_radius)
    # It extrudes outward (in +Y direction) from the cylinder surface.
    # Center the block at (0, cyl_radius + block_width/2, cyl_height/2 - block_height/2)
    # so it aligns with the top center of the cylinder and sits flush at the top.

    # The block is centered at:
    #   x = 0 (centered along the length of the cylinder)
    #   y = cyl_radius + block_width/2  (sitting on the curved surface, extending outward)
    #   z = cyl_height/2 - block_height/2  (flush with the top of the cylinder, hanging down)

    block_x = 0.0
    block_y = cyl_radius + block_width / 2.0
    block_z = cyl_height / 2.0 - block_height / 2.0

    mouthpiece = (
        cq.Workplane("XY")
        .box(block_length, block_width, block_height, centered=True)
        .translate((block_x, block_y, block_z))
    )

    # --- Union the two parts ---
    final_result = whistle_body.union(mouthpiece)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00689273/gpt_generated.stl")