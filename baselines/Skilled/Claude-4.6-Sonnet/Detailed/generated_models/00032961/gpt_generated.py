
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 1.49973
    width = 0.16071
    thickness = 0.05357
    hole_diameter = 0.080357
    hole_radius = hole_diameter / 2

    # The rectangle with semi-circular ends (stadium/discorectangle shape)
    # The semi-circles have radius = width/2
    radius = width / 2

    # The straight portion length (center-to-center of the two semi-circles)
    straight_length = length - width  # subtract both semi-circle diameters

    # Create the stadium shape using the Fluent API
    # We'll build it as a closed wire: rectangle with rounded ends
    result = (
        cq.Workplane("XY")
        .sketch()
        .slot(length, width)
        .finalize()
        .extrude(thickness)
    )

    # Add holes near the center of each semi-circular end
    # The centers of the semi-circles are at x = ±straight_length/2, y = 0
    hole_offset = straight_length / 2

    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints([(-hole_offset, 0), (hole_offset, 0)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00032961/gpt_generated.stl")