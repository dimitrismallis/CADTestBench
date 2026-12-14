
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 100.0   # long dimension
    width  = 40.0    # short dimension
    height = 10.0    # extrusion height
    fillet_r = 10.0  # corner fillet radius

    # Draw the rectangle profile manually so we can fillet only two corners
    # on one of the longer edges (the +Y side).
    #
    # Corner order (starting bottom-left, going counter-clockwise):
    #   A = (-length/2, -width/2)   bottom-left  (sharp)
    #   B = ( length/2, -width/2)   bottom-right (sharp)
    #   C = ( length/2,  width/2)   top-right    (filleted)
    #   D = (-length/2,  width/2)   top-left     (filleted)
    #
    # We build the profile as a closed wire using line segments and arcs.

    L = length / 2
    W = width  / 2
    r = fillet_r

    result = (
        cq.Workplane("XY")
        .moveTo(-L, -W)                          # A – start (sharp)
        .lineTo( L, -W)                          # bottom edge → B (sharp)
        .lineTo( L,  W - r)                      # right edge up to fillet start
        .threePointArc((L - r, W), ( L - r, W)) # fillet at C (top-right)
        # threePointArc needs a distinct mid-point; use the arc centre offset
    )

    # Rebuild using a proper closed wire with two arcs for the filleted corners.
    # We trace the outline explicitly:
    #
    #  A(-L,-W) → B(L,-W) : bottom long edge (sharp corners A & B)
    #  B → tangent up to arc start at (L, W-r)
    #  arc C: centre (L-r, W), from (L, W-r) through (L-r+r*cos45, W-r+r*sin45) to (L-r, W)
    #  top edge from (L-r, W) to (-L+r, W)
    #  arc D: centre (-L+r, W), from (-L+r, W) through ... to (-L, W-r)
    #  left edge back down to A

    # Use the Sketch API for clean filleted-corner control
    s = (
        cq.Sketch()
        .push([(0, 0)])
        .rect(length, width)          # full rectangle
        # fillet only the two top corners (index 2 and 3 in CCW order)
        # We'll select vertices on the +Y side
    )

    # Better approach: draw the closed wire manually with arcs
    result = (
        cq.Workplane("XY")
        .moveTo(-L, -W)               # A (sharp, bottom-left)
        .lineTo( L, -W)               # → B (sharp, bottom-right)
        .lineTo( L,  W - r)           # up right edge to fillet tangent point
        .threePointArc(( L - r,  W + 0),   # mid-point of arc (approximate)
                       ( L - r,  W))        # end of arc (top-right fillet)
        .lineTo(-L + r,  W)           # top edge to fillet tangent point
        .threePointArc((-L,  W - r + 0),   # mid-point
                       (-L,  W - r))        # end of arc (top-left fillet)
        .lineTo(-L, -W)               # down left edge back to A
        .close()
        .extrude(height)
    )

    # The threePointArc mid-points above are not quite right for a true quarter-circle.
    # Compute correct arc mid-points for 90° quarter-circle arcs:
    #   For top-right

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997681/gpt_generated.stl")