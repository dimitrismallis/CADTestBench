
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 1.5
    width = 0.40625
    height = 0.023438

    hole_diameter = 0.046875
    hole_radius = hole_diameter / 2.0

    side_padding = 0.048699      # padding from the long sides (Y direction)
    width_padding = 0.039062     # padding from the short end (X direction) for the single hole
    left_padding = 0.242188      # padding from left end for the two holes
    right_padding = 0.242228     # padding from right end for the two holes

    # --- Base rectangle extruded to height ---
    # Box centered at origin by default
    base = cq.Workplane("XY").box(length, width, height)

    # The box is centered, so:
    # X ranges from -length/2 to +length/2
    # Y ranges from -width/2  to +width/2
    # Z ranges from -height/2 to +height/2

    half_l = length / 2.0
    half_w = width / 2.0

    # --- Hole positions ---
    # Single hole: centered along width (Y=0), near one end (left end)
    # X position: from left edge (-half_l) + width_padding
    x_single = -half_l + width_padding
    y_single = 0.0

    # Two holes: near the opposite (right) end, symmetrically placed
    # X position: from right edge (+half_l) - right_padding
    x_pair = half_l - right_padding
    # Y positions: symmetric about center, offset by side_padding from edges
    y_pair_top = half_w - side_padding
    y_pair_bot = -(half_w - side_padding)

    # --- Drill holes on top face ---
    result = (
        base
        .faces(">Z").workplane()
        # Single hole near left end
        .pushPoints([(x_single, y_single)])
        .hole(hole_diameter)
        .faces(">Z").workplane()
        # Two holes near right end
        .pushPoints([(x_pair, y_pair_top), (x_pair, y_pair_bot)])
        .hole(hole_diameter)
    )

    # --- Translate so base aligns with Z=0 ---
    # Currently the box is centered at Z=0, so base is at Z=-height/2
    # Move up by height/2 so base sits at Z=0
    result = result.translate((0, 0, height / 2.0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00996473/gpt_generated.stl")