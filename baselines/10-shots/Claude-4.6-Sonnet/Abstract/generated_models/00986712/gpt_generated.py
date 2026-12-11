
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 80.0   # long dimension (X)
    width  = 40.0   # short dimension (Y)
    height = 10.0   # extrusion height
    fillet_r = 8.0  # corner fillet radius
    hole_d   = 6.0  # hole diameter
    margin   = 12.0 # distance from rounded corners to hole centres

    # Build the rounded-corner profile using a 2-D wire.
    # The rectangle sits centred on the origin.
    # We round the two corners on the +Y (top) long edge:
    #   top-left  corner: (-length/2, +width/2)
    #   top-right corner: (+length/2, +width/2)
    # The bottom two corners remain sharp.

    half_l = length / 2.0
    half_w = width  / 2.0
    r = fillet_r

    # Trace the outline counter-clockwise starting from bottom-left
    result = (
        cq.Workplane("XY")
        .moveTo(-half_l, -half_w)                       # bottom-left  (sharp)
        .lineTo( half_l, -half_w)                       # bottom-right (sharp)
        .lineTo( half_l,  half_w - r)                   # up to fillet start (right)
        .threePointArc((half_l - r, half_w), (half_l - r, half_w))  # placeholder – use tangentArcPoint instead
    )

    # Rebuild cleanly with explicit arc segments for the two top corners
    pts = []   # not used – build via lineTo / tangentArcPoint

    profile = (
        cq.Workplane("XY")
        .moveTo(-half_l, -half_w)                    # A – bottom-left  (sharp)
        .lineTo( half_l, -half_w)                    # B – bottom-right (sharp)
        .lineTo( half_l,  half_w - r)                # C – right side, fillet start
        # top-right rounded corner
        .tangentArcPoint((half_l - r, half_w), relative=False)
        .lineTo(-half_l + r,  half_w)               # D – top edge to fillet start
        # top-left rounded corner
        .tangentArcPoint((-half_l, half_w - r), relative=False)
        .lineTo(-half_l, -half_w)                    # back to A
        .close()
    )

    # Extrude the profile
    solid = profile.extrude(height)

    # Add two through-holes on the top face (+Y side), one near each rounded corner.
    # Hole centres sit at  x = ±(half_l - margin),  y = half_w - margin
    hole_y = half_w - margin
    hole_x = half_l - margin

    solid = (
        solid
        .faces(">Z").workplane()
        .pushPoints([( hole_x, hole_y),
                     (-hole_x, hole_y)])
        .hole(hole_d)
    )

    return solid

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00986712/gpt_generated.stl")