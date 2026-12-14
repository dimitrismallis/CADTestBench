
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    length = 0.668421
    width = 0.334211
    height = 0.668421
    circle_diameter = 0.2625
    circle_radius = circle_diameter / 2.0

    # The square block occupies from (0,0) to (length, width)
    # The circular cutout is at the top-right corner: (length, width)
    # We need to draw the outer profile with the corner cutout as a single closed wire

    # Corner center of the circle (top-right corner)
    cx = length / 2.0   # in local workplane coords (centered box)
    cy = width / 2.0

    # Since box is centered at origin, the top-right corner is at (length/2, width/2)
    # The circle center is at the top-right corner
    # We need to cut a quarter circle from that corner

    # Build the profile as a closed wire using line segments and an arc
    # Starting from bottom-left corner, going clockwise:
    # Points of the rectangle corners:
    # BL = (-length/2, -width/2)
    # BR = ( length/2, -width/2)
    # TR = ( length/2,  width/2)  <- corner with cutout
    # TL = (-length/2,  width/2)

    half_l = length / 2.0
    half_w = width / 2.0
    r = circle_radius

    # The arc goes from (half_l - r, half_w) to (half_l, half_w - r)
    # with center at (half_l, half_w) — quarter circle cutting the corner
    # Arc midpoint (on the circle, at 45 degrees from center):
    arc_mid_x = half_l - r + r * math.cos(math.radians(45)) * (1 - 1/math.sqrt(2)) + r / math.sqrt(2)
    arc_mid_y = half_w - r + r * math.sin(math.radians(45)) * (1 - 1/math.sqrt(2)) + r / math.sqrt(2)

    # More precisely, arc midpoint at 45 degrees from center (half_l, half_w):
    # angle measured from center going inward: the arc spans from 180° to 270° 
    # (in standard coords relative to center at top-right corner)
    # At 225° (midpoint): center + r*(cos225, sin225)
    arc_mid_x = half_l + r * math.cos(math.radians(225))
    arc_mid_y = half_w + r * math.sin(math.radians(225))

    # Profile points:
    # Start at bottom-left, go counter-clockwise (standard for extrusion)
    # BL -> BR -> (arc start on bottom edge of cutout) -> arc -> (arc end on left edge of cutout) -> TL -> BL

    # Arc start: (half_l, half_w - r)  [on the right edge, below top-right corner]
    # Arc end:   (half_l - r, half_w)  [on the top edge, left of top-right corner]
    # Arc mid:   computed above

    profile = (
        cq.Workplane("XY")
        .moveTo(-half_l, -half_w)                    # BL
        .lineTo(half_l, -half_w)                     # BR
        .lineTo(half_l, half_w - r)                  # up right edge to arc start
        .threePointArc((arc_mid_x, arc_mid_y),
                       (half_l - r, half_w))         # arc cutting the corner
        .lineTo(-half_l, half_w)                     # TL
        .close()                                     # back to BL
    )

    # Extrude the profile
    result = profile.extrude(height)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00685823/gpt_generated.stl")