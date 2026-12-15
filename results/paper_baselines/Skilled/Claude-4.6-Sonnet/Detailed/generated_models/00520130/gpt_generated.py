
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    main_length = 1.05
    main_width = 0.375
    main_height = 0.9

    # Groove/tab rectangle dimensions
    tab_length = 0.6
    tab_width = 0.15

    # Create the main extruded rectangle
    main_body = (
        cq.Workplane("XY")
        .rect(main_length, main_width)
        .extrude(main_height)
    )

    # --- Left side tab ---
    # The left face of the main body is at x = -main_length / 2
    # We want to attach a tab that protrudes outward (in the -X direction)
    # The tab is centered on the left face, so its center in X is at:
    #   x = -main_length/2 - tab_width/2
    # and centered in Y and Z relative to the main body

    left_tab = (
        cq.Workplane("YZ")
        .workplane(offset=-(main_length / 2))   # position at left face, moving in -X
        .center(0, main_height / 2)              # center vertically on the face
        .rect(tab_length, main_height)
        .extrude(tab_width)                      # extrude outward in -X direction
    )

    # --- Right side tab ---
    # The right face of the main body is at x = +main_length / 2
    # The tab protrudes outward in the +X direction

    right_tab = (
        cq.Workplane("YZ")
        .workplane(offset=(main_length / 2))    # position at right face
        .center(0, main_height / 2)             # center vertically on the face
        .rect(tab_length, main_height)
        .extrude(-tab_width)                    # extrude outward in +X direction
    )

    # Combine all parts
    final_result = main_body.union(left_tab).union(right_tab)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520130/gpt_generated.stl")