
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    radius = 30.0          # Circle radius
    extrude_height = 20.0  # Extrusion height

    # Trapezoid cutout parameters (at the top of the circle)
    trap_top_half = 4.0    # Half-width of the top (shorter) edge of trapezoid
    trap_bot_half = 8.0    # Half-width of the bottom (longer) edge of trapezoid
    trap_height = 12.0     # Height of the trapezoid cutout

    # The trapezoid is positioned at the top of the circle.
    # The bottom edge of the trapezoid sits inside the circle,
    # and the top edge reaches toward (or to) the circle boundary.
    # We place the trapezoid so its top edge is at y = radius (top of circle)
    # and it cuts downward into the circle.

    top_y = radius                  # top edge of trapezoid at the top of circle
    bot_y = radius - trap_height    # bottom edge of trapezoid

    # Four corners of the isosceles trapezoid (top edge is shorter)
    trap_top_left  = (-trap_top_half, top_y)
    trap_top_right = ( trap_top_half, top_y)
    trap_bot_right = ( trap_bot_half, bot_y)
    trap_bot_left  = (-trap_bot_half, bot_y)

    # We need to find the angles on the circle corresponding to the
    # bottom corners of the trapezoid so we can draw the arc correctly.
    # The circle arc goes from the bottom-right corner of the trapezoid,
    # around the bottom and left side, back to the bottom-left corner.

    angle_bot_right = math.degrees(math.atan2(bot_y, trap_bot_half))
    angle_bot_left  = math.degrees(math.atan2(bot_y, -trap_bot_half))

    # Build the profile as a closed wire using the Fluent API:
    # Start at trap_top_left, go clockwise:
    #   1. Line along top edge to trap_top_right
    #   2. Line down-right to trap_bot_right
    #   3. Arc clockwise around the circle from trap_bot_right back to trap_bot_left
    #   4. Line up-left back to trap_top_left

    # For the arc we need a mid-point on the circle on the far side (bottom).
    # Going clockwise from trap_bot_right to trap_bot_left means passing through
    # the bottom of the circle at (0, -radius).
    arc_mid = (0.0, -radius)

    profile = (
        cq.Workplane("XY")
        .moveTo(trap_top_left[0], trap_top_left[1])
        .lineTo(trap_top_right[0], trap_top_right[1])
        .lineTo(trap_bot_right[0], trap_bot_right[1])
        .threePointArc(arc_mid, (trap_bot_left[0], trap_bot_left[1]))
        .lineTo(trap_top_left[0], trap_top_left[1])
        .close()
    )

    # Extrude the profile
    result = profile.extrude(extrude_height)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681831/gpt_generated.stl")