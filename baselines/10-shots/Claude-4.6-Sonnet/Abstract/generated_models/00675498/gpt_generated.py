
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    # Rectangle: larger side = 60mm, smaller side = 30mm, width = 40mm
    rect_length = 60.0   # larger side of rectangle
    rect_height = 30.0   # smaller side (~half of larger)
    extrude_depth = 40.0 # extrusion depth (width)

    # Right trapezoid dimensions:
    # The longer base connects to one end of the rectangle (= rect_height = 30mm)
    # The shorter top = 15mm, and the trapezoid extends horizontally
    trap_longer_base = rect_height   # 30mm - connects to the right end of rectangle
    trap_shorter_top = 15.0          # shorter parallel side
    trap_width = 30.0                # horizontal extent of trapezoid

    # Build the combined 2D profile in the XY plane
    # Rectangle occupies x: 0 to rect_length, y: 0 to rect_height
    # Trapezoid is attached to the right end (x = rect_length),
    # spanning x: rect_length to rect_length + trap_width
    # Right trapezoid: right angle at bottom-right corner
    # Bottom goes from (rect_length, 0) to (rect_length + trap_width, 0)  -- longer base side
    # Top goes from   (rect_length, rect_height) to (rect_length + trap_width, trap_shorter_top)
    # The vertical right side: (rect_length + trap_width, 0) to (rect_length + trap_width, trap_shorter_top)
    # The slanted left side connects rectangle top-right to trapezoid top-right

    # Combined polygon vertices (counter-clockwise):
    # Start at origin, go around the full profile
    pts = [
        (0, 0),                                              # bottom-left of rectangle
        (rect_length + trap_width, 0),                       # bottom-right of trapezoid (right angle corner)
        (rect_length + trap_width, trap_shorter_top),        # top-right of trapezoid (right angle corner)
        (rect_length, rect_height),                          # top-right of rectangle / top-left of trapezoid
        (0, rect_height),                                    # top-left of rectangle
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00675498/gpt_generated.stl")