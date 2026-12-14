
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main square dimensions
    main_size = 50.0
    main_height = 20.0

    # Smaller square dimensions (1/5th the size)
    small_size = main_size / 5.0  # 10mm
    cut_depth = main_height  # Cut through the full height

    # Create the main extruded square (centered at origin)
    main_box = (
        cq.Workplane("XY")
        .rect(main_size, main_size)
        .extrude(main_height)
    )

    # The main square's top-right corner is at (main_size/2, main_size/2)
    # The small square's top-right corner should touch this point.
    # Small square center offset: top-right corner of small square = top-right corner of main square
    # So small square center = (main_size/2 - small_size/2, main_size/2 - small_size/2)
    small_cx = main_size / 2.0 - small_size / 2.0
    small_cy = main_size / 2.0 - small_size / 2.0

    # Create the cutting tool (small box at top-right corner)
    # Position it so its top-right corner aligns with the main square's top-right corner
    cut_box = (
        cq.Workplane("XY")
        .center(small_cx, small_cy)
        .rect(small_size, small_size)
        .extrude(main_height)
    )

    # Subtract the small box from the main box
    result = main_box.cut(cut_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00520976/gpt_generated.stl")