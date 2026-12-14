import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    cyl_radius = 10
    cyl_height = 5
    hole_radius = cyl_radius / 2
    channel_width = 4
    channel_length = 6  # length of the square (should be enough to reach past the cylinder edge)

    # Create main cylinder
    result = (
        cq.Workplane("XY")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Cut center hole
    result = (
        result
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutBlind(-cyl_height)
    )

    # Position the square so that its inner edge is tangent to the cylinder
    # The inner edge of the square should be at cyl_radius, so center is at (cyl_radius + channel_length/2, 0)
    square_center_x = cyl_radius + channel_length / 2
    square_center_y = 0

    # Cut the square channel along the full height of the cylinder, ensuring it is connected to the cylinder's outer edge
    result = (
        result
        .faces(">Z")
        .workplane()
        .center(cyl_radius, 0)
        .rect(channel_length, channel_width)
        .cutBlind(-cyl_height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00672309/gpt_generated.stl')