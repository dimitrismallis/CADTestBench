
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    main_length = 0.636792
    main_width = 0.56638
    height = 0.099057

    tab_length = main_length + 0.113207 * 2  # = 0.863206
    tab_width = 0.141509

    hole_diameter = 0.318396
    hole_radius = hole_diameter / 2

    # --- Build the cross/plus-like puzzle piece profile using Sketch API ---
    # Main rectangle centered at origin
    # Two smaller rectangles on top and bottom (along Y axis, connected at center of longer edges)
    # "longer edges" of the main rectangle are the ones along X (length = 0.636792)
    # So tabs extend in the +Y and -Y directions

    # Main rect: length=0.636792 (X), width=0.56638 (Y)
    # Tab rects: length=tab_length (X), width=tab_width (Y)
    #   Top tab centered at y = main_width/2 + tab_width/2
    #   Bottom tab centered at y = -(main_width/2 + tab_width/2)

    tab_y_offset = main_width / 2 + tab_width / 2

    sketch = (
        cq.Sketch()
        .rect(main_length, main_width)
        .rect(tab_length, tab_width, mode="a")  # this would overlap center, need to position
    )

    # Use push/move approach with Workplane instead
    # Build the profile as a union of rectangles using Workplane 2D operations

    # Create main rectangle as a wire
    main_rect = cq.Workplane("XY").rect(main_length, main_width)

    # Create top tab
    top_tab = cq.Workplane("XY").center(0, tab_y_offset).rect(tab_length, tab_width)

    # Create bottom tab
    bottom_tab = cq.Workplane("XY").center(0, -tab_y_offset).rect(tab_length, tab_width)

    # Use Sketch API to union the rectangles properly
    s = (
        cq.Sketch()
        .rect(main_length, main_width)
        .reset()
        .push([(0, tab_y_offset)])
        .rect(tab_length, tab_width)
        .reset()
        .push([(0, -tab_y_offset)])
        .rect(tab_length, tab_width)
        .reset()
    )

    # Extrude the sketch
    result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(height)
    )

    # Cut circular hole through center
    result = (
        result
        .faces(">Z")
        .workplane()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997071/gpt_generated.stl")