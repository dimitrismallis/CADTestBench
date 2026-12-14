
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Book parameters
    page_length = 0.46077   # half-width of each page (x-direction)
    page_width  = 0.75      # depth of the book (y-direction)
    page_height = 0.048077  # thickness of each page

    # The two pages meet at the spine (center top edge) forming an obtuse angle.
    # We'll tilt each page outward from the spine.
    # Let's define the opening angle: total opening ~120 degrees (obtuse),
    # so each page is tilted 60 degrees from vertical (30 degrees from horizontal).
    half_angle_deg = 30.0   # each page tilts 30° below horizontal from spine
    half_angle_rad = math.radians(half_angle_deg)

    # --- Build left page ---
    # The left page: rectangle lying flat, then rotated so its inner edge
    # (right edge at x=0) is at the spine, tilting downward to the left.
    left_page = (
        cq.Workplane("XY")
        .box(page_length, page_width, page_height, centered=(False, True, False))
    )
    # Rotate left page: pivot about the right edge (x = page_length, z = 0)
    # Tilt the left page upward on the left side → rotate around Y axis
    # We want the spine edge (at x=page_length) to be at top, page opens to the left
    # Rotate about Y axis by +half_angle_deg at the spine edge
    left_page = (
        left_page
        .translate((-page_length, 0, 0))  # move so spine edge is at x=0
        .rotate((0, -page_width/2, 0), (0, page_width/2, 0), half_angle_deg)
    )

    # --- Build right page ---
    right_page = (
        cq.Workplane("XY")
        .box(page_length, page_width, page_height, centered=(False, True, False))
    )
    # Rotate right page: spine edge at x=0, page opens to the right
    # Rotate about Y axis by -half_angle_deg
    right_page = (
        right_page
        .rotate((0, -page_width/2, 0), (0, page_width/2, 0), -half_angle_deg)
    )

    # --- Combine both pages ---
    # Union the two pages together; they share the spine edge at x=0, z=0
    final_result = left_page.union(right_page)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681053/gpt_generated.stl")