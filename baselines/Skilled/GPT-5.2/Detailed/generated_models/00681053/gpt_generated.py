
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    page_len = 0.46077   # along X from spine outward
    page_wid = 0.75      # along Y
    page_thk = 0.048077  # along Z

    # Open angle between the two covers/pages (obtuse)
    open_angle_deg = 120.0
    half_angle = open_angle_deg / 2.0

    # Build each "page" as a thin box whose inner long edge lies on the Y axis (the spine line).
    # We create a box centered at origin, then shift it so its inner edge is at x=0.
    page = (
        cq.Workplane("XY")
        .box(page_len, page_wid, page_thk, centered=True)
        .translate((page_len / 2.0, 0, page_thk / 2.0))  # inner edge at x=0, bottom at z=0
    )

    # Rotate pages about the Z axis around the spine line (the Y axis at x=0).
    # This ensures the two rectangles share only the spine edge.
    left_page = page.rotate((0, 0, 0), (0, 0, 1), +half_angle)
    right_page = page.rotate((0, 0, 0), (0, 0, 1), -half_angle)

    # Union them into a single solid "open book"
    final_result = left_page.union(right_page)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681053/gpt_generated.stl")