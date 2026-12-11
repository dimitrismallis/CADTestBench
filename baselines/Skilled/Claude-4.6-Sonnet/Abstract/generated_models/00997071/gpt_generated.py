
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    main_width = 80.0
    main_height = 50.0
    extrude_depth = 10.0

    tab_width = 20.0
    tab_height = 20.0

    hole_radius = 12.0

    # --- Build the 2D profile using a Sketch ---
    # Main rectangle centered at origin: x in [-40, 40], y in [-25, 25]
    # Left tab: centered at (-40 - tab_width/2, 0), size tab_width x tab_height
    # Right tab: centered at (40 + tab_width/2, 0), size tab_width x tab_height

    s = (
        cq.Sketch()
        # Main rectangle
        .rect(main_width, main_height)
        # Left tab (connected to center of left edge)
        .push([(-main_width / 2 - tab_width / 2, 0)])
        .rect(tab_width, tab_height)
        # Right tab (connected to center of right edge)
        .push([(main_width / 2 + tab_width / 2, 0)])
        .rect(tab_width, tab_height)
    )

    # --- Extrude the sketch ---
    result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(extrude_depth)
    )

    # --- Create a circular hole at the center of the top face ---
    result = (
        result
        .faces(">Z")
        .workplane()
        .hole(hole_radius * 2)  # hole() takes diameter
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997071/gpt_generated.stl")