
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Part 1: Base rectangle
    len1 = 1.40217
    wid1 = 0.062517
    h1 = 0.75

    part1 = (
        cq.Workplane("XY")
        .box(len1, wid1, h1, centered=[True, True, False])
    )

    # Part 2: Second rectangle on top of first
    len2 = 1.27174
    wid2 = 0.103421
    h2 = 0.75

    part2 = (
        cq.Workplane("XY")
        .workplane(offset=h1)
        .box(len2, wid2, h2, centered=[True, True, False])
    )

    # Part 3: Isosceles trapezoid on top of second rectangle
    # Base width = 1.33696, angle = 72 degrees
    # The trapezoid is "vertically opposite" meaning it narrows upward
    base_width = 1.33696
    angle_deg = 72.0
    h3 = 0.75

    # Calculate top width using the angle
    # The angle is measured from the vertical side to the slanted side
    # tan(angle) = (base_width - top_width) / 2 / h3
    # top_width = base_width - 2 * h3 * tan(angle_deg degrees from vertical)
    # Actually, angle of 72 degrees from horizontal means:
    # The slant angle from vertical = 90 - 72 = 18 degrees
    # horizontal offset = h3 * tan(18 degrees)
    angle_rad = math.radians(angle_deg)
    # Interpreting angle as the interior base angle of the trapezoid
    # horizontal offset on each side = h3 / tan(angle_deg)
    h_offset = h3 / math.tan(angle_rad)
    top_width = base_width - 2 * h_offset

    # Ensure top_width is positive and slightly smaller than base
    if top_width <= 0:
        # Use a small positive value
        top_width = base_width * 0.1

    # The trapezoid length matches the second rectangle length (len2)
    # but positioned so its width is slightly longer than wid2
    # We'll use the trapezoid as an extrusion of a trapezoidal profile in XZ plane
    # The trapezoid cross-section is in the Y direction (width)

    # Trapezoid vertices (centered at origin in XY, extruded in Z... 
    # but we need it in the width direction)
    # Let's build the trapezoid profile in the YZ plane and extrude along X

    # Profile in YZ plane:
    # Bottom (at z=0 relative to part3 base): y from -base_width/2 to +base_width/2
    # Top (at z=h3): y from -top_width/2 to +top_width/2

    z_base = h1 + h2  # starting z for part3

    # Create trapezoid as a 2D profile extruded along X axis
    # Profile points in YZ plane (Y is width, Z is height)
    pts = [
        (-base_width / 2, 0),
        (base_width / 2, 0),
        (top_width / 2, h3),
        (-top_width / 2, h3),
    ]

    # Use a workplane on the XZ plane to draw the trapezoid profile
    # and extrude along Y... Actually let's use the YZ workplane

    # Build using shell/loft approach or polygon extrusion
    # We'll create the profile on the YZ plane and extrude along X

    part3 = (
        cq.Workplane("YZ")
        .workplane(offset=-len2 / 2)
        .moveTo(pts[0][0], z_base + pts[0][1])
        

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00009843/gpt_generated.stl")