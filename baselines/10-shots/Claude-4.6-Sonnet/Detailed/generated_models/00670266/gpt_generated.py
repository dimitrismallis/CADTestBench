
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    length = 1.08869
    width = 0.870954
    height = 0.108869
    fillet_r = 0.217746
    hole_dia = 0.195965
    hole_offset_from_left = 0.228625

    # Create the base rectangle and extrude
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Fillet the top edges (edges on the top face that run along the length direction)
    # The top edges are at z = height
    # We want to fillet the top edges - specifically the ones near the top of the tag
    # "Round the top edges" means the edges at the top face
    result = (
        result
        .edges(">Z")
        .fillet(fillet_r)
    )

    # The hole is positioned at offset 0.228625 from the left edge
    # The rectangle is centered at origin, so left edge is at x = -length/2
    # hole x position = -length/2 + hole_offset_from_left
    hole_x = -length / 2 + hole_offset_from_left
    # "Centered just below the top edges" - position near the top of the tag
    # Top edge is at y = width/2, place hole near top
    hole_y = width / 2 - hole_offset_from_left

    result = (
        result
        .faces(">Z")
        .workplane()
        .center(hole_x, hole_y)
        .hole(hole_dia)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670266/gpt_generated.stl")