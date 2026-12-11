
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Base rectangle
    base_length = 80.0
    base_width  = 40.0
    base_height = 6.0

    # Hollow cutout: half the size of the original
    hollow_length = base_length / 2
    hollow_width  = base_width  / 2
    hollow_depth  = base_height  # cut all the way through

    # Second rectangle (on top, 3/4 size, 1/4 extrusion)
    mid_length = base_length * 0.75
    mid_width  = base_width  * 0.75
    mid_height = base_height * 0.25

    # Tiny rectangles
    tiny_length = 4.0
    tiny_width  = 2.5
    tiny_height = base_height * 0.15   # very small extrusion

    # Offset of tiny rects from center along X (first line of symmetry = X axis)
    # "either side of the second shape's first line of symmetry" → placed left/right of X=0
    tiny_x_offset = mid_length * 0.25   # quarter-way out from center

    # "slightly below second line of symmetry" → second line of symmetry = Y axis center line
    # so slightly below Y=0 in the mid-shape's local frame
    tiny_y_offset = -mid_width * 0.15

    # Z positions
    mid_z    = base_height                        # sits on top of base
    tiny_z   = base_height + mid_height           # sits on top of mid shape

    # --- Build the base rectangle with hollow ---
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
        # Cut the hollow in the center
        .faces(">Z").workplane()
        .rect(hollow_length, hollow_width)
        .cutBlind(-hollow_depth)
    )

    # --- Build the mid rectangle (3/4 size, 1/4 extrusion) ---
    mid = (
        cq.Workplane("XY")
        .workplane(offset=mid_z)
        .rect(mid_length, mid_width)
        .extrude(mid_height)
    )

    # --- Build the two tiny rectangles ---
    # Left tiny rect (negative X side of first line of symmetry)
    tiny_left = (
        cq.Workplane("XY")
        .workplane(offset=tiny_z)
        .center(-tiny_x_offset, tiny_y_offset)
        .rect(tiny_length, tiny_width)
        .extrude(tiny_height)
    )

    # Right tiny rect (positive X side of first line of symmetry)
    tiny_right = (
        cq.Workplane("XY")
        .workplane(offset=tiny_z)
        .center(tiny_x_offset, tiny_y_offset)
        .rect(tiny_length, tiny_width)
        .extrude(tiny_height)
    )

    # --- Combine all parts ---
    final_result = (
        base
        .union(mid)
        .union(tiny_left)
        .union(tiny_right)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00522865/gpt_generated.stl")