
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # First rectangle (main box)
    main_length = 0.75
    main_width = 0.75
    main_height = 0.00195

    # Second rectangle (smaller tab)
    tab_length = 0.281257
    tab_width = 0.0625
    tab_height = main_height / 2  # starts halfway up the height of the first rectangle

    # Create the main box centered at origin
    main_box = (
        cq.Workplane("XY")
        .box(main_length, main_width, main_height, centered=True)
    )

    # The right edge of the main box is at x = main_length / 2
    # The tab should connect to the right edge, so its left face aligns with x = main_length / 2
    # Tab center x = main_length/2 + tab_length/2
    tab_center_x = main_length / 2 + tab_length / 2
    tab_center_y = 0  # centered in Y
    # "starting halfway up its height" means the tab starts at z = 0 (mid-plane) and goes up
    # So tab bottom is at z = 0, tab top is at z = tab_height
    tab_center_z = tab_height / 2  # center of tab in Z

    # Create the tab box
    tab_box = (
        cq.Workplane("XY")
        .center(tab_center_x, tab_center_y)
        .workplane(offset=tab_center_z)
        .box(tab_length, tab_width, tab_height, centered=True)
    )

    # Union the two shapes
    result = main_box.union(tab_box)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00000960/gpt_generated.stl")