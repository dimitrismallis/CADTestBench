
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main plate dimensions
    length = 0.03547   # x
    width  = 1.27689   # y
    height = 0.14188   # z

    # Hole dimensions
    hole_length = 0.03547
    hole_width  = 0.5677508
    hole_height = 0.094585

    # Padding between holes and edges
    padding = 0.047292

    # Create the main plate centered at origin
    plate = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # The two holes are symmetric about the XZ plane (y=0)
    # Total width = 1.27689
    # Each hole width = 0.5677508
    # Padding between holes = 0.047292
    # Check: 2 * hole_width + padding + 2 * edge_gap = width
    # edge_gap = (width - 2 * hole_width - padding) / 2
    edge_gap = (width - 2 * hole_width - padding) / 2
    # Center of each hole in y:
    # hole 1 (negative y): -(padding/2 + hole_width/2)
    # hole 2 (positive y): +(padding/2 + hole_width/2)
    hole_y_offset = padding / 2 + hole_width / 2

    # Hole z position: centered in the plate height, but extruded negatively
    # We'll cut from the top face downward by hole_height
    # Hole x: same as plate length (full through in x)
    # Hole z: centered in plate? The hole height is 0.094585, plate height 0.14188
    # "extruded negatively" - cut from top face down

    # Create holes by cutting
    # Hole 1: centered at y = -hole_y_offset
    # Hole 2: centered at y = +hole_y_offset

    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints([(0, -hole_y_offset), (0, hole_y_offset)])
        .rect(hole_length, hole_width)
        .cutBlind(-hole_height)
    )

    # Translate: offset 0.111555 in y, centered in z
    # "centered in z based on height" means z offset = 0 (already centered)
    # y offset = 0.111555
    result = result.translate((0, 0.111555, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521437/gpt_generated.stl")