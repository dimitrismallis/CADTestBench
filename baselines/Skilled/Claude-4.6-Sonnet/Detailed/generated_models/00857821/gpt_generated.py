
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    diameter = 0.374906
    height = 0.1875

    # Derived values
    radius = diameter / 2
    circle_cx = diameter / 2
    circle_cy = diameter * 2 - 0.187124

    # Polygon points
    p0 = (0, 0)
    p1 = (0, diameter)
    p2 = ((diameter * 0.7) + 0.01883 - 0.0001, diameter)

    # Create the circle shape
    circle_shape = (
        cq.Workplane("XY")
        .moveTo(circle_cx, circle_cy)
        .circle(radius)
        .extrude(height)
    )

    # Create the polygon (triangle) shape
    polygon_shape = (
        cq.Workplane("XY")
        .moveTo(p0[0], p0[1])
        .lineTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .close()
        .extrude(height)
    )

    # Union the two shapes
    combined = circle_shape.union(polygon_shape)

    # Mirror to create the full heart shape
    # The heart is formed by mirroring the combined shape about the vertical axis
    # through the center (x = diameter/2)
    mirrored = combined.mirror(
        mirrorPlane="YZ",
        basePointVector=(diameter / 2, 0, 0)
    )

    heart = combined.union(mirrored)

    # Translate to center vertically (shift by -height/2 so it's centered at z=0)
    heart = heart.translate((0, 0, -height / 2))

    return heart

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00857821/gpt_generated.stl")