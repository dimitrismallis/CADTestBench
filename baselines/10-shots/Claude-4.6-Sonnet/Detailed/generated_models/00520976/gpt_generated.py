
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Create the main box: 0.75 x 0.75 x 0.25
    main_box = (
        cq.Workplane("XY")
        .box(0.75, 0.75, 0.25, centered=False)
    )

    # The main box goes from (0,0,0) to (0.75, 0.75, 0.25)
    # Top-right corner of the main square is at (0.75, 0.75)
    # The smaller square (0.15 x 0.15) should have its top-right corner touching (0.75, 0.75)
    # So the smaller square goes from (0.60, 0.60) to (0.75, 0.75) in X-Y

    small_size = 0.75 / 5  # = 0.15

    # The smaller square centered at (0.75 - small_size/2, 0.75 - small_size/2)
    # with its top-right corner at (0.75, 0.75)
    cx = 0.75 - small_size / 2  # 0.675
    cy = 0.75 - small_size / 2  # 0.675

    # Create the cutting tool: extrude the small square from z=0 down by 0.5 (or just make it tall enough to cut through)
    # We need to negatively extrude by 0.5 units from the top face (z=0.25)
    # So the cutter goes from z=0.25 down to z=0.25-0.5 = z=-0.25
    cutter = (
        cq.Workplane("XY")
        .workplane(offset=0.25)
        .center(cx, cy)
        .rect(small_size, small_size)
        .extrude(0.5, both=False)
    )

    # Subtract the cutter from the main box
    result = main_box.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520976/gpt_generated.stl")