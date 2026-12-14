
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    main_w = 80
    main_h = 50
    thickness = 10

    # Tab dimensions (smaller rectangles on the longer sides)
    tab_w = 20
    tab_h = 15

    # Hole radius
    hole_r = 12

    # Create the main rectangle
    main_rect = cq.Workplane("XY").rect(main_w, main_h)

    # Create left tab: centered on the left edge (x = -main_w/2 - tab_w/2, y = 0)
    left_tab_cx = -(main_w / 2 + tab_w / 2)
    left_tab = cq.Workplane("XY").center(left_tab_cx, 0).rect(tab_w, tab_h)

    # Create right tab: centered on the right edge (x = main_w/2 + tab_w/2, y = 0)
    right_tab_cx = (main_w / 2 + tab_w / 2)
    right_tab = cq.Workplane("XY").center(right_tab_cx, 0).rect(tab_w, tab_h)

    # Build the combined profile by unioning the faces
    # Use a sketch approach: draw all rectangles and extrude
    result = (
        cq.Workplane("XY")
        .rect(main_w, main_h)
        .extrude(thickness)
    )

    left_tab_solid = (
        cq.Workplane("XY")
        .center(left_tab_cx, 0)
        .rect(tab_w, tab_h)
        .extrude(thickness)
    )

    right_tab_solid = (
        cq.Workplane("XY")
        .center(right_tab_cx, 0)
        .rect(tab_w, tab_h)
        .extrude(thickness)
    )

    # Union all parts
    puzzle_body = result.union(left_tab_solid).union(right_tab_solid)

    # Add circular hole at the center of the object
    puzzle_piece = (
        puzzle_body
        .faces(">Z")
        .workplane()
        .hole(hole_r * 2)  # hole() takes diameter
    )

    return puzzle_piece

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00997071/gpt_generated.stl")