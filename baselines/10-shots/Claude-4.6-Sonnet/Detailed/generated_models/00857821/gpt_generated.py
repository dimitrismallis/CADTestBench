
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    diameter = 0.374906
    height = 0.1875

    # Circle parameters
    cx = diameter / 2
    cy = diameter * 2 - 0.187124
    radius = diameter / 2

    # Polygon points
    p0 = (0, 0)
    p1 = (0, diameter)
    p2 = ((diameter * 0.7) + 0.01883 - 0.0001, diameter)

    # Create the circle as a 2D face
    circle = (
        cq.Workplane("XY")
        .moveTo(cx, cy)
        .circle(radius)
    )

    # Create the polygon (triangle) as a 2D face
    polygon = (
        cq.Workplane("XY")
        .moveTo(p0[0], p0[1])
        .lineTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .close()
    )

    # Extrude both shapes
    circle_3d = circle.extrude(height)
    polygon_3d = polygon.extrude(height)

    # Union the two shapes
    combined = circle_3d.union(polygon_3d)

    # Translate to center vertically (shift down by height/2)
    combined = combined.translate((0, 0, -height / 2))

    return combined

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00857821/gpt_generated.stl")