
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # First (main) rectangle dimensions
    rect1_width  = 60.0
    rect1_height = 40.0
    rect1_depth  = 5.0   # extrusion thickness (Z)

    # Second (smaller) rectangle dimensions
    rect2_width  = 30.0
    rect2_height = 20.0
    rect2_depth  = 5.0

    # --- First rectangle (centered at origin) ---
    part1 = cq.Workplane("XY").box(rect1_width, rect1_height, rect1_depth)

    # The right edge of rect1 is at x = rect1_width / 2 = 30
    # "Halfway up" means starting at y = 0 (center of rect1 height)
    # and extending upward to y = rect1_height / 2 = 20
    #
    # rect2 is centered at:
    #   x = right_edge_of_rect1 + rect2_width / 2
    #   y = rect1_height / 4   (midpoint between y=0 and y=rect1_height/2)
    #   z = 0 (same plane)

    rect2_center_x = rect1_width / 2 + rect2_width / 2
    rect2_center_y = rect1_height / 4   # halfway between y=0 and top edge
    rect2_center_z = 0.0

    part2 = (
        cq.Workplane("XY")
        .center(rect2_center_x, rect2_center_y)
        .box(rect2_width, rect2_height, rect2_depth)
    )

    # --- Combine both parts ---
    final_result = part1.union(part2)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00000960/gpt_generated.stl")