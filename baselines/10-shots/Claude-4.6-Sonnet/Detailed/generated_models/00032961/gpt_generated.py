
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.49973
    width = 0.16071
    thickness = 0.05357
    hole_diameter = 0.080357
    hole_radius = hole_diameter / 2

    # The stadium/discorectangle shape:
    # Rectangle of length x width with semicircular ends
    # The total length includes the two semicircles
    # Semicircle radius = width / 2
    r = width / 2
    # The straight portion length
    straight_len = length - width  # subtract two radii (one full diameter)

    # Create the stadium shape using a path or direct sketch
    # We'll build it as a 2D wire: two straight lines + two semicircles
    half_straight = straight_len / 2

    result = (
        cq.Workplane("XY")
        .sketch()
        .push([(0, 0)])
        .slot(length, width, angle=0)
        .finalize()
        .extrude(thickness)
    )

    # Add two holes near the center of each semicircular end
    # The centers of the semicircles are at x = ±half_straight, y = 0
    hole_offset_x = half_straight

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(hole_offset_x, 0), (-hole_offset_x, 0)])
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00032961/gpt_generated.stl")