
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    big_size = 0.75
    big_height = 0.25
    small_size = big_size / 5.0  # 0.15 units

    # Step 1: Create the main box (0.75 x 0.75 x 0.25)
    # Box is centered by default, so it spans from -0.375 to +0.375 in X and Y
    main_box = cq.Workplane("XY").rect(big_size, big_size).extrude(big_height)

    # The top-right corner of the main box is at (0.375, 0.375) in XY
    # The small square (0.15 x 0.15) must have its top-right corner touching (0.375, 0.375)
    # So the center of the small square is at:
    #   x_center = 0.375 - small_size/2 = 0.375 - 0.075 = 0.300
    #   y_center = 0.375 - small_size/2 = 0.375 - 0.075 = 0.300
    small_cx = (big_size / 2.0) - (small_size / 2.0)  # 0.300
    small_cy = (big_size / 2.0) - (small_size / 2.0)  # 0.300

    # Step 2: Negatively extrude the small square from the top face downward by 0.5 units
    # We place the workplane on the top face (Z = 0.25) and draw the small square there,
    # then cut downward (cutBlind) by 0.5 units
    result = (
        main_box
        .faces(">Z")
        .workplane()
        .center(small_cx, small_cy)
        .rect(small_size, small_size)
        .cutBlind(-0.5)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520976/gpt_generated.stl")