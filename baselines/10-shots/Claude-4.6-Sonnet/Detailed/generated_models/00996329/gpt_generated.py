
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    width = 0.333333
    height = 0.083333
    length = 0.666667  # 0.75 - height

    # Define the L-shaped profile as a closed polygon
    # The L-shape consists of:
    # - A vertical arm: width x (length + height) tall
    # - A horizontal arm: (full_horizontal) x height
    # Total bounding box: some_width x (length + height)
    
    # L-shape points (2D profile in XY plane):
    # Bottom-left corner going clockwise:
    # The L has:
    #   - A vertical leg: width wide, (length + height) tall
    #   - A horizontal leg: extends to the right, height tall
    # Let's define total height = length + height, total width = width * 2 (horizontal arm same width)
    
    total_height = length + height  # 0.75
    horizontal_arm_width = width    # same width for the horizontal arm
    
    # L-shape vertices (starting bottom-left, going counter-clockwise):
    # The vertical arm goes full height, horizontal arm extends to the right at the bottom
    pts = [
        (0, 0),                              # bottom-left
        (horizontal_arm_width * 2, 0),       # bottom-right of horizontal arm
        (horizontal_arm_width * 2, height),  # top-right of horizontal arm
        (width, height),                     # inner corner
        (width, total_height),               # top of vertical arm (right)
        (0, total_height),                   # top of vertical arm (left)
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(width)
    )
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00996329/gpt_generated.stl")