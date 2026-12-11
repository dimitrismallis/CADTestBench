
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions in meters (CadQuery uses mm by default, but we'll work in meters here)
    length = 0.06       # outer length
    width = 0.06        # outer width
    height = 0.75       # extrusion height
    padding = 0.0045    # wall thickness (inside padding on all sides)

    # Inner dimensions
    inner_length = length - 2 * padding
    inner_width = width - 2 * padding

    # Create the outer rectangular profile
    outer = cq.Workplane("XY").rect(length, width)

    # Create the inner rectangular profile (hole)
    inner = cq.Workplane("XY").rect(inner_length, inner_width)

    # Build the pipe by extruding the outer profile and cutting the inner profile
    pipe = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
        .faces(">Z")
        .workplane()
        .rect(inner_length, inner_width)
        .cutThruAll()
    )

    return pipe

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670259/gpt_generated.stl")