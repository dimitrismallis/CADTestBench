
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the star points
    star_points = [
        (0, 0.07722659),
        (0.01489577, 0.03904715),
        (0.07129721, 0.03904715),
        (0.01778815, 0.01070181),
        (0.05105054, -0.0378901),
        (0, -0.0083879),
        (-0.0539429, -0.03470857),
        (-0.02183747, 0.006074),
        (-0.07071871, 0.02429601),
        (-0.01865585, 0.036444),
        (0.0, 0.0772265),  # closing point
    ]

    extrude_height = 0.0634998086654784
    scale_factor = 9.711714302145034

    # Build the star profile using the Fluent API
    # Start at the first point, then draw lines to each subsequent point
    wp = cq.Workplane("XY")

    # Move to the starting point and build the polyline
    start = star_points[0]
    wp = wp.moveTo(start[0], start[1])

    for pt in star_points[1:]:
        wp = wp.lineTo(pt[0], pt[1])

    # Close the wire
    wp = wp.close()

    # Extrude the star profile
    star_solid = wp.extrude(extrude_height)

    # Scale the model by the given factor
    # Use the underlying shape and apply scaling
    scaled_shape = star_solid.val().scale(scale_factor)

    # Wrap back into a Workplane
    final_result = cq.Workplane("XY").add(scaled_shape)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681589/gpt_generated.stl")