
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Heart shape parameters
    height = 10  # extrusion height in mm

    # Build the heart shape using spline points
    # A heart can be parameterized using the equations:
    # x = 16 * sin(t)^3
    # y = 13*cos(t) - 5*cos(2t) - 2*cos(3t) - cos(4t)
    # scaled to reasonable mm dimensions

    scale = 3.0  # scale factor to get mm dimensions
    num_points = 100

    points = []
    for i in range(num_points):
        t = 2 * math.pi * i / num_points
        x = scale * 16 * (math.sin(t) ** 3)
        y = scale * (13 * math.cos(t)
                     - 5 * math.cos(2 * t)
                     - 2 * math.cos(3 * t)
                     - math.cos(4 * t))
        points.append((x, y))

    # Close the spline by appending the first point
    points.append(points[0])

    # Create the heart shape as a closed spline and extrude
    result = (
        cq.Workplane("XY")
        .spline(points, periodic=False, makeWire=True)
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00857821/gpt_generated.stl")