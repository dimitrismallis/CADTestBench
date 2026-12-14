
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.16102
    width = 0.0729
    height = 1.5
    hole_diameter = 0.072899
    hole_radius = hole_diameter / 2

    # Rectangle is centered at origin in XY plane, extruded in Z
    # X range: -length/2 to +length/2
    # Left edge is at x = -length/2, right edge at x = +length/2

    # Left hole: 0.252909 from left edge
    left_hole_x = -length / 2 + 0.252909
    # Right hole: 0.127776 from right edge
    right_hole_x = length / 2 - 0.127776

    # Both holes are 0.595655 from the top of the rectangle
    # Top of rectangle is at z = height/2 (since box is centered)
    hole_z = height / 2 - 0.595655

    # Holes are parallel to each other and go through the width (Y direction)
    # So we drill holes along Y axis at the given X and Z positions

    result = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Cut holes parallel to Y axis (through the width)
    # Use the XZ plane face to position holes
    result = (
        result
        .faces(">Y")
        .workplane()
        .center(left_hole_x, hole_z)
        .circle(hole_radius)
        .cutThruAll()
    )

    result = (
        result
        .faces(">Y")
        .workplane()
        .center(right_hole_x, hole_z)
        .circle(hole_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00033093/gpt_generated.stl")