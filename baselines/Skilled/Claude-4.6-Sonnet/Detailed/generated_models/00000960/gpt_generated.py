
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Main rectangle dimensions
    main_length = 0.75
    main_width = 0.75
    main_height = 0.00195

    # Second (tab) rectangle dimensions
    tab_length = 0.281257
    tab_width = 0.0625
    tab_height = main_height  # same height as main rectangle

    # --- Main Rectangle (Box) ---
    # Centered at origin by default
    main_box = cq.Workplane("XY").box(main_length, main_width, main_height)

    # --- Second Rectangle (Tab) ---
    # The tab connects to the RIGHT edge of the main rectangle.
    # "Right edge" means at x = main_length / 2
    # "Starting halfway up its height" means the tab begins at z = 0 (mid-height of main box)
    # and extends upward by tab_height.
    #
    # The tab is centered in Y relative to the main box (centered on the right edge).
    # Tab center X = main_length/2 + tab_length/2
    # Tab center Y = 0 (centered)
    # Tab bottom Z = 0 (halfway up main box height, since main box spans -main_height/2 to +main_height/2)
    # Tab center Z = tab_height / 2

    tab_center_x = main_length / 2 + tab_length / 2
    tab_center_y = 0.0
    tab_center_z = tab_height / 2  # bottom of tab at z=0, top at z=tab_height

    tab_box = (
        cq.Workplane("XY")
        .center(tab_center_x, tab_center_y)
        .box(tab_length, tab_width, tab_height, centered=(True, True, False))
    )

    # --- Combine both shapes ---
    final_result = main_box.union(tab_box)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00000960/gpt_generated.stl")