
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    vert_width = 10       # width of the vertical rectangle
    vert_height = 80      # height (length) of the vertical rectangle
    extrude_depth = 5     # extrusion depth for both parts

    horiz_length = vert_height / 4   # horizontal bar length (~1/4 of vertical)
    horiz_width = vert_width          # same width as vertical rectangle

    # Offset from top: place the horizontal bar near the top of the vertical bar
    # Center of vertical rect is at y=0, so top is at y = vert_height/2
    # Place horizontal bar so its bottom edge aligns ~1/4 from the top
    horiz_center_y = (vert_height / 2) - (horiz_width / 2)

    # --- Vertical rectangle (stem of the T) ---
    vertical_part = (
        cq.Workplane("XY")
        .center(0, 0)
        .rect(vert_width, vert_height)
        .extrude(extrude_depth)
    )

    # --- Horizontal rectangle (crossbar of the T), skewed/offset to near top ---
    horizontal_part = (
        cq.Workplane("XY")
        .center(0, horiz_center_y)
        .rect(horiz_length, horiz_width)
        .extrude(extrude_depth)
    )

    # Combine both parts
    final_result = vertical_part.union(horizontal_part)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00998300/gpt_generated.stl")