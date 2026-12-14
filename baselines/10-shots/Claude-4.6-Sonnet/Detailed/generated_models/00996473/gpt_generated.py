
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 1.5
    width = 0.40625
    height = 0.023438
    hole_diameter = 0.046875
    hole_radius = hole_diameter / 2

    # Padding values
    side_padding = 0.048699
    width_padding = 0.039062
    left_padding = 0.242188
    right_padding = 0.242228

    # Create the base rectangular box
    # Centered at origin by default in CadQuery
    base = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The box is centered at origin, so:
    # X ranges from -length/2 to +length/2
    # Y ranges from -width/2 to +width/2
    # Z ranges from -height/2 to +height/2

    # Hole positions (in world coordinates, centered box):
    # Single hole near one end (left end, negative X side):
    # X position: -length/2 + left_padding
    # Y position: centered along width = 0

    # Two holes near the opposite end (right end, positive X side):
    # X position: +length/2 - right_padding
    # Y positions: +width/2 - width_padding - side_padding and -(width/2 - width_padding - side_padding)
    # Actually, let's interpret:
    # side_padding: distance from the side edges (Y direction)
    # width_padding: additional padding from width edge

    # Single hole (left end):
    x1 = -length / 2 + left_padding
    y1 = 0.0

    # Two holes (right end), symmetrically placed:
    x2 = length / 2 - right_padding
    y2_top = width / 2 - width_padding - side_padding
    y2_bot = -(width / 2 - width_padding - side_padding)

    # Create holes using the top face workplane
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([(x1, y1), (x2, y2_top), (x2, y2_bot)])
        .hole(hole_diameter)
    )

    # Translate so that the base aligns with Z=0 (move up by half height)
    result = result.translate((0, 0, height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996473/gpt_generated.stl")