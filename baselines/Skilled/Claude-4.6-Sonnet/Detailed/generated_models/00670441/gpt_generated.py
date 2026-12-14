
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side_length = 1.00328
    height = 0.271665
    rotate_z = 22.4       # degrees around Z-axis
    rotate_x = -90.0      # degrees around X-axis
    translate = (-0.176576, 0, 0.286546)

    # For a regular octagon with side length s,
    # the circumradius (center to vertex) is:
    # R = s / (2 * sin(pi/8))
    n_sides = 8
    R = side_length / (2 * math.sin(math.pi / n_sides))

    # Create the regular octagon using polygon and extrude
    result = (
        cq.Workplane("XY")
        .polygon(n_sides, 2 * R)  # polygon takes number of sides and diameter
        .extrude(height)
    )

    # Apply rotations and translation using the Assembly or direct shape transforms
    # We'll use the shape's rotate and translate methods via val()
    solid = result.val()

    # Rotate around Z-axis by rotate_z degrees
    solid = solid.rotate(
        cq.Vector(0, 0, 0),
        cq.Vector(0, 0, 1),
        rotate_z
    )

    # Rotate around X-axis by rotate_x degrees
    solid = solid.rotate(
        cq.Vector(0, 0, 0),
        cq.Vector(1, 0, 0),
        rotate_x
    )

    # Translate to the target position
    solid = solid.translate(cq.Vector(*translate))

    # Wrap back into a Workplane
    final_result = cq.Workplane("XY").add(solid)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670441/gpt_generated.stl")