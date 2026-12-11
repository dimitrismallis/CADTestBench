
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    horiz_length = 0.024896      # horizontal section of the L
    vert_length = 0.752339       # vertical section length
    extrude_depth = 0.018672     # extrusion depth

    # We'll define the L-shape profile in 2D on the XY plane.
    # The L consists of:
    #   1. A horizontal section (short, along X)
    #   2. A vertical section (tall, along Y) with a slight curve (spline)
    #
    # Profile outline (closed wire):
    #
    #  Start at origin (0, 0)
    #  Go right along horizontal: (horiz_length, 0)
    #  Go up along vertical (with spline curve) to: (horiz_length, vert_length)
    #  Go left back to: (0, vert_length)  -- top of vertical section
    #  Go down along left edge (straight) back to: (0, 0)
    #
    # The "slight curve" on the vertical section is modeled as a spline
    # on the right edge of the vertical section, bulging slightly outward.

    # Thickness of the L arms
    thickness = horiz_length  # use horizontal length as the arm thickness

    # Key points for the L-shape:
    # Bottom-left corner
    p0 = (0, 0)
    # Bottom-right corner (end of horizontal section)
    p1 = (horiz_length, 0)
    # Top of vertical section, right side (with slight curve)
    p2 = (horiz_length, vert_length)
    # Top of vertical section, left side
    p3 = (0, vert_length)

    # For the spline on the right edge (vertical section),
    # we add a control point that curves slightly outward (in +X direction)
    # midpoint with a small bulge
    mid_y = vert_length / 2.0
    bulge = horiz_length * 0.3  # slight outward curve

    spline_pts = [
        p1,
        (horiz_length + bulge, mid_y),
        p2,
    ]

    # Build the closed 2D profile using CadQuery wire building
    result = (
        cq.Workplane("XY")
        .moveTo(p0[0], p0[1])
        # Bottom edge: horizontal section
        .lineTo(p1[0], p1[1])
        # Right edge of vertical section: spline with slight curve
        .spline(
            spline_pts[1:],  # intermediate + end points
            includeCurrent=True,
            tangents=[(0, 1), (0, 1)]  # tangents pointing upward at start and end
        )
        # Top edge: go left
        .lineTo(p3[0], p3[1])
        # Left edge: straight line back down to origin
        .close()
        # Extrude to create 3D object
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00995733/gpt_generated.stl")