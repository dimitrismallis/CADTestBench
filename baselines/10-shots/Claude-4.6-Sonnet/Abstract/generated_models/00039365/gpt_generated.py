
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parallelogram parameters
    width = 80       # base width
    height = 60      # height of parallelogram
    offset = 20      # horizontal offset for the slant
    thickness = 15   # extrusion thickness

    # Define parallelogram vertices (bottom-left, bottom-right, top-right, top-left)
    p0 = (0, 0)
    p1 = (width, 0)
    p2 = (width + offset, height)
    p3 = (offset, height)

    # Create the parallelogram and extrude it
    parallelogram = (
        cq.Workplane("XY")
        .moveTo(*p0)
        .lineTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .close()
        .extrude(thickness)
    )

    # Compute center of the parallelogram face for placing the square
    cx = (p0[0] + p1[0] + p2[0] + p3[0]) / 4  # = (0 + 80 + 100 + 20) / 4 = 50
    cy = (p0[1] + p1[1] + p2[1] + p3[1]) / 4  # = (0 + 0 + 60 + 60) / 4 = 30

    # Square hole parameters
    square_size = 25  # side length of the square hole

    # Cut a square hole through the parallelogram (negative extrusion)
    result = (
        parallelogram
        .faces(">Z")
        .workplane()
        .moveTo(cx, cy)
        .rect(square_size, square_size)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00039365/gpt_generated.stl")