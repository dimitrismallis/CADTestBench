
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Heart shape parameters
    scale = 10.0
    extrude_height = 5.0

    # Generate heart curve points using parametric equations
    # x = 16 * sin^3(t)
    # y = 13*cos(t) - 5*cos(2t) - 2*cos(3t) - cos(4t)
    num_points = 100
    points = []
    for i in range(num_points):
        t = 2 * math.pi * i / num_points
        x = 16 * (math.sin(t) ** 3)
        y = (13 * math.cos(t)
             - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t)
             - math.cos(4 * t))
        points.append((x * scale / 16, y * scale / 16))

    # Close the spline by appending the first point
    points.append(points[0])

    # Build the heart profile using a spline and extrude it
    heart = (
        cq.Workplane("XY")
        .spline(points)
        .close()
        .extrude(extrude_height)
    )

    # Add a small fillet to soften the edges
    heart = heart.edges("|Z").fillet(0.3)

    return heart

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00857821/gpt_generated.stl")