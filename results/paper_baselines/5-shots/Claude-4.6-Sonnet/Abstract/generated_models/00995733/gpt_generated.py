
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define the L-shape with a curved vertical section
    # The vertical section is tall and slightly curved (bowed outward)
    # The horizontal section is significantly smaller

    # Key dimensions
    total_height = 80      # Total height of the L
    horiz_length = 30      # Horizontal arm length (significantly smaller)
    horiz_thickness = 12   # Thickness of horizontal arm
    vert_thickness = 14    # Thickness of vertical arm
    curve_bulge = 6        # How much the vertical section bows outward
    extrude_depth = 15     # Extrusion depth

    # We'll build the L-shape profile using a series of points and splines
    # Origin at bottom-left corner of the L

    # Points defining the L outline (counter-clockwise):
    # Bottom-left of vertical arm (with curve on left side)
    # Bottom-right corner
    # End of horizontal arm
    # Top of horizontal arm
    # Inner corner
    # Top of vertical arm
    # Back along the curved left side

    # The left side of the vertical section will be slightly curved (bowed left)
    # using a spline through control points

    result = (
        cq.Workplane("XY")
        .sketch()
        # Build the L-shape as a face using polyline + spline
    )

    # Build the profile manually using wire/edge approach
    # Points for the outer profile of the L (going clockwise from bottom-left):

    # Bottom-left (start of curved left edge, bottom)
    p0 = (0, 0)
    # Bottom-right of vertical arm
    p1 = (vert_thickness, 0)
    # Inner corner bottom of horizontal arm
    p2 = (vert_thickness, horiz_thickness)
    # Tip of horizontal arm bottom
    p3 = (vert_thickness + horiz_length, horiz_thickness)
    # Tip of horizontal arm top
    p4 = (vert_thickness + horiz_length, horiz_thickness * 2)
    # Inner corner top of horizontal arm / bottom of upper vertical section inner
    p5 = (vert_thickness, horiz_thickness * 2)
    # Top-right of vertical arm
    p6 = (vert_thickness, total_height)
    # Top-left of vertical arm
    p7 = (0, total_height)

    # The left side (from p7 back to p0) will be a slight curve
    # Control point for the curve (bowing outward to the left)
    ctrl_mid = (-curve_bulge, total_height / 2)

    # Build the shape using CadQuery's 2D wire tools
    profile = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .lineTo(*p4)
        .lineTo(*p5)
        .lineTo(*p6)
        .lineTo(*p7)
        # Curved left side of vertical section using a spline
        .spline(
            [p7, ctrl_mid, p0],
            includeCurrent=False,
            makeWire=False
        )
        .close()
        .extrude(extrude_depth)
    )

    return profile

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00995733/gpt_generated.stl")