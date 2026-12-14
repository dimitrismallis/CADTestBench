
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangular plate
    length = 1.125
    width = 1.5
    height = 0.039474

    # Hole parameters
    hole_diameter = 0.059211
    hole_radius = hole_diameter / 2

    # Inset from edges
    inset_length = 0.108553   # inset from left edge (along X)
    inset_width = 0.098684    # inset from top/bottom edges (along Y)

    # Create the base rectangle centered at origin
    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The box is centered at origin:
    # X ranges from -length/2 to +length/2
    # Y ranges from -width/2 to +width/2
    # Holes are on the left side, inset from left edge
    # Left edge is at x = -length/2
    # Hole X position: -length/2 + inset_length
    hole_x = -length / 2 + inset_length

    # Top hole Y position: width/2 - inset_width
    # Bottom hole Y position: -width/2 + inset_width
    hole_y_top = width / 2 - inset_width
    hole_y_bottom = -width / 2 + inset_width

    # Add holes through the top face
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(hole_x, hole_y_top), (hole_x, hole_y_bottom)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670454/gpt_generated.stl")