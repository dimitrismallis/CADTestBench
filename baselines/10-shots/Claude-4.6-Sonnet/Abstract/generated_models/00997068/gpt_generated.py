
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the main long rectangle
    main_length = 200  # mm - very long
    main_width = 40    # mm
    main_height = 5    # mm - slight extrusion

    # Dimensions for the small rectangular cutout (~1/4 the length)
    cutout_length = main_length / 4   # 50mm
    cutout_width = main_width / 2     # 20mm
    cutout_height = main_height       # full depth cutout

    # Create the main long rectangular box
    main_box = (
        cq.Workplane("XY")
        .box(main_length, main_width, main_height, centered=True)
    )

    # Position the cutout towards the bottom-right of the main rectangle
    # Right side: x offset = main_length/2 - cutout_length/2 (near right edge)
    # Bottom side: y offset = -(main_width/2 - cutout_width/2) (near bottom edge)
    cutout_x = (main_length / 2) - (cutout_length / 2) - 5   # 5mm inset from right edge
    cutout_y = -((main_width / 2) - (cutout_width / 2))       # aligned to bottom edge

    # Subtract the cutout from the main box
    result = (
        main_box
        .faces(">Z").workplane()
        .center(cutout_x, cutout_y)
        .rect(cutout_length, cutout_width)
        .cutBlind(-main_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997068/gpt_generated.stl")