
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Book parameters
    page_length = 0.46077   # length of each page (half-book width)
    page_width = 0.75       # depth of the book
    page_height = 0.048077  # thickness of each page stack

    # The two pages meet at the spine (center) forming an obtuse angle
    # Let's define the opening angle - obtuse means > 90 degrees between pages
    # We'll use ~150 degrees total opening (75 degrees from vertical on each side)
    half_angle = 75.0  # degrees from the spine (vertical) for each page

    # Create left page
    # The page lies flat, then we rotate it around the spine edge
    # Spine is along Y axis at x=0
    # Each page: length along X, width along Y, height along Z

    # Left page: rotated so it opens to the left at half_angle from vertical
    # Right page: rotated so it opens to the right at half_angle from vertical

    # For the left page:
    # - One edge (spine edge) is at x=0, z=0
    # - The page extends in the -X direction when flat
    # - Rotate around Y axis by (90 - half_angle) degrees to tilt it

    # Angle from horizontal plane
    tilt_angle = 90.0 - half_angle  # degrees from horizontal

    # Create right page as a box, then rotate and position
    # Right page: spine at x=0, extends in +X direction
    right_page = (
        cq.Workplane("XY")
        .box(page_length, page_width, page_height, centered=False)
    )

    # Rotate right page around Y axis (spine) by tilt_angle upward
    # The spine edge is at x=0, z=0 of the box
    right_page = right_page.rotate((0, 0, 0), (0, 1, 0), tilt_angle)

    # Create left page: mirror of right page
    # Start same box but extending in -X direction
    left_page = (
        cq.Workplane("XY")
        .box(page_length, page_width, page_height, centered=False)
    )
    # Move it so spine edge is at x=0 (box goes from -page_length to 0)
    left_page = left_page.translate((-page_length, 0, 0))

    # Rotate left page around Y axis by -tilt_angle (mirror of right)
    left_page = left_page.rotate((0, 0, 0), (0, 1, 0), -tilt_angle)

    # Union the two pages
    result = right_page.union(left_page)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681053/gpt_generated.stl")