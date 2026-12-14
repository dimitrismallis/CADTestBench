
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side = 60      # square side length (mm)
    radius = 30    # cutout radius (mm)
    height = 20    # extrusion height (mm)

    # The circular cutout removes a quadrant from the top-right corner.
    # Arc center is at (side, side) — the top-right corner.
    # Arc starts at (side, side - radius) on the right edge,
    # passes through the midpoint at 225° from +X axis (into the square),
    # and ends at (side - radius, side) on the top edge.

    # Midpoint of arc at 225 degrees from center (side, side):
    # point = (side + radius*cos(225°), side + radius*sin(225°))
    mid_angle = math.radians(225)
    mid_x = side + radius * math.cos(mid_angle)
    mid_y = side + radius * math.sin(mid_angle)

    result = (
        cq.Workplane("XY")
        .moveTo(0, 0)                    # bottom-left
        .lineTo(side, 0)                 # bottom-right
        .lineTo(side, side - radius)     # up right edge to arc start
        .threePointArc((mid_x, mid_y),   # midpoint of arc
                       (side - radius, side))  # arc end on top edge
        .lineTo(0, side)                 # left along top edge
        .close()
        .extrude(height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00685823/gpt_generated.stl")