
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    outer_width   = 40.0   # total outer width of the U
    outer_height  = 35.0   # total outer height of the U arms
    wall_thick    = 6.0    # thickness of U walls and bottom
    depth         = 20.0   # extrusion depth (into the page)

    # Cap (closing rectangle) parameters
    cap_width     = outer_width + 10.0  # wider than the U
    cap_height    = wall_thick          # same thickness as walls

    # Derived inner dimensions
    inner_width   = outer_width - 2 * wall_thick
    inner_height  = outer_height - wall_thick   # open top

    # --- Build the 2D profile on the XY plane ---
    # We'll construct the closed profile as a single wire using line segments.
    #
    # Layout (Y up, X right, origin at bottom-center of cap):
    #
    #   cap spans from x = -cap_width/2  to  x = +cap_width/2  at y = 0..cap_height
    #   U outer spans from x = -outer_width/2 to +outer_width/2, y = cap_height .. cap_height+outer_height
    #   U inner (cutout) from x = -inner_width/2 to +inner_width/2, y = cap_height+wall_thick .. top
    #
    # Profile vertices (counter-clockwise):

    cw  = cap_width   / 2
    ow  = outer_width / 2
    iw  = inner_width / 2

    y0  = 0.0                            # bottom of cap
    y1  = cap_height                     # top of cap / bottom of U outer
    y2  = y1 + wall_thick                # bottom of U inner cutout
    y3  = y1 + outer_height              # top of U arms

    # Vertices traversed counter-clockwise starting from bottom-left of cap:
    pts = [
        (-cw,  y0),   # 0  bottom-left  of cap
        ( cw,  y0),   # 1  bottom-right of cap
        ( cw,  y1),   # 2  top-right    of cap
        ( ow,  y1),   # 3  outer bottom-right of U
        ( ow,  y3),   # 4  top-right of right arm
        ( iw,  y3),   # 5  inner top-right
        ( iw,  y2),   # 6  inner bottom-right (floor of cutout)
        (-iw,  y2),   # 7  inner bottom-left  (floor of cutout)
        (-iw,  y3),   # 8  inner top-left
        (-ow,  y3),   # 9  top-left of left arm
        (-ow,  y1),   # 10 outer bottom-left of U
        (-cw,  y1),   # 11 top-left of cap
    ]

    # Build the closed wire
    wire = (
        cq.Workplane("XY")
        .moveTo(*pts[0])
    )
    for pt in pts[1:]:
        wire = wire.lineTo(*pt)
    wire = wire.close()

    # Extrude along Z
    result = wire.extrude(depth)

    # --- Cosmetic edge softening ---
    result = result.edges("|Z").fillet(1.5)

    return result


final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00034256/gpt_generated.stl")