
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    circle_diameter = 0.15
    circle_radius = circle_diameter / 2
    cylinder_height = 0.0375

    rect_length = 0.691425
    rect_width = 0.093715
    rect_height = 0.02625

    # Step 1: Create the base cylinder (circle extruded)
    cylinder = (
        cq.Workplane("XY")
        .circle(circle_radius)
        .extrude(cylinder_height)
    )

    # Step 2: Create the rectangle (stem of thermometer)
    # The rectangle should extend from the top edge of the circle
    # Position it so one end aligns with the circle center and extends outward
    # The rectangle is centered on Y, offset in X so it starts at the circle edge

    # Rectangle starts at x=0 (circle center) and extends to x=rect_length
    # Width is rect_width, centered on Y axis
    # Height is rect_height (slightly less than cylinder_height)

    # Offset in X: start from circle center, extend in +X direction
    x_offset = rect_length / 2  # center of rectangle from origin

    rectangle = (
        cq.Workplane("XY")
        .center(x_offset, 0)
        .rect(rect_length, rect_width)
        .extrude(rect_height)
    )

    # Step 3: Combine cylinder and rectangle
    thermometer = cylinder.union(rectangle)

    # Step 4: Rotate the entire assembly for proper orientation
    # Rotate 90 degrees around the X axis so it stands upright (vertical thermometer)
    thermometer = thermometer.rotate((0, 0, 0), (1, 0, 0), 90)

    final_result = thermometer
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520699/gpt_generated.stl")