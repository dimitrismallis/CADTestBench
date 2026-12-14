
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    rect_length = 0.647727
    rect_width = 0.051136
    rect_height = 0.025568

    # Small square dimensions
    sq_length = rect_length / 16  # approximately 0.040483
    sq_width = rect_width          # 0.051136
    sq_height = rect_height / 3   # approximately 0.008523

    # Create the main rectangular box centered at origin
    main_box = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height)
    )

    # The main box spans from -rect_length/2 to +rect_length/2 in X
    # The small squares are positioned symmetrically on the shorter edges (at ±X ends)
    # Center of each small square in X: ±(rect_length/2 + sq_length/2)
    # But "on the center of the rectangle's shorter edges" means on top of the short ends
    # They sit on top of the main box (z offset) and extend outward from the short edges

    # Position: centered on the short edges, so X center at ±(rect_length/2 + sq_length/2)
    # Y center at 0 (centered on width)
    # Z: sitting on top of the main box, so z_center = rect_height/2 + sq_height/2

    x_offset = rect_length / 2 + sq_length / 2
    z_offset = rect_height / 2 + sq_height / 2

    # Create left small square
    left_sq = (
        cq.Workplane("XY")
        .center(-x_offset, 0)
        .box(sq_length, sq_width, sq_height)
        .translate((0, 0, z_offset))
    )

    # Create right small square
    right_sq = (
        cq.Workplane("XY")
        .center(x_offset, 0)
        .box(sq_length, sq_width, sq_height)
        .translate((0, 0, z_offset))
    )

    # Combine all parts
    result = main_box.union(left_sq).union(right_sq)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00672272/gpt_generated.stl")