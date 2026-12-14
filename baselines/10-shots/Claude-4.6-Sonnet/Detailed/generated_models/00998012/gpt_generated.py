
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base block dimensions
    base_length = 0.9375
    base_width = 1.5
    base_height = 0.375

    # L-shaped block dimensions
    l_arm1_length = 0.234375
    l_arm1_height = 0.328125
    l_arm2_length = base_length  # 0.9375

    # Create the base rectangular block
    base_block = (
        cq.Workplane("XY")
        .box(base_length, base_width, base_height)
    )

    # The L-shaped sketch sits on top of the base block
    # Base block top face is at z = base_height / 2
    top_z = base_height / 2

    # Define the L-shape vertices
    # The L-shape is positioned at one corner of the base rectangle
    # Base rectangle spans: x from -base_length/2 to base_length/2
    #                       y from -base_width/2 to base_width/2
    # Align L-shape with the corner at (-base_length/2, -base_width/2)

    # L-shape:
    # Arm 1: length = l_arm1_length along x, height (y-extent) = base_width
    # Arm 2: length = base_length along x, height (y-extent) = l_arm1_height
    # Together they form an "L"

    # Corner reference: bottom-left corner of base = (-base_length/2, -base_width/2)
    x0 = -base_length / 2
    y0 = -base_width / 2

    # L-shape vertices (going around the perimeter):
    # Start at bottom-left corner, go clockwise
    # Vertical arm: x from x0 to x0 + l_arm1_length, y from y0 to y0 + base_width
    # Horizontal arm: x from x0 to x0 + base_length, y from y0 to y0 + l_arm1_height

    pts = [
        (x0, y0),                                          # bottom-left
        (x0 + base_length, y0),                            # bottom-right
        (x0 + base_length, y0 + l_arm1_height),            # step inner-right
        (x0 + l_arm1_length, y0 + l_arm1_height),          # step inner corner
        (x0 + l_arm1_length, y0 + base_width),             # top of vertical arm right
        (x0, y0 + base_width),                             # top-left
    ]

    # Create the L-shaped extrusion on top of the base block
    l_block = (
        cq.Workplane("XY")
        .workplane(offset=top_z)
        .polyline(pts)
        .close()
        .extrude(l_arm1_height)
    )

    # Combine base block and L-shaped block
    result = base_block.union(l_block)

    # Translate vertically by half the height of the base block to center the structure
    result = result.translate((0, 0, -base_height / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00998012/gpt_generated.stl")