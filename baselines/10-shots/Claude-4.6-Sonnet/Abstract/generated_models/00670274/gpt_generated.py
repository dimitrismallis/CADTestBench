
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    rect_width = 100
    rect_height = 60
    thickness = 5

    # Corner cutout dimensions
    cutout_size = 10

    # Create the base rectangle (extruded)
    base = (
        cq.Workplane("XY")
        .rect(rect_width, rect_height)
        .extrude(thickness)
    )

    # Define corner positions for the cutouts
    # Each corner offset so the cutout sits exactly at the corner
    half_w = rect_width / 2
    half_h = rect_height / 2
    offset = cutout_size / 2  # center of each cutout square from the edge

    corners = [
        ( half_w - offset,  half_h - offset),  # top-right
        (-half_w + offset,  half_h - offset),  # top-left
        ( half_w - offset, -half_h + offset),  # bottom-right
        (-half_w + offset, -half_h + offset),  # bottom-left
    ]

    # Cut square notches at each corner
    result = base
    for (cx, cy) in corners:
        result = (
            result
            .faces(">Z").workplane()
            .center(cx, cy)
            .rect(cutout_size, cutout_size)
            .cutThruAll()
        )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670274/gpt_generated.stl")