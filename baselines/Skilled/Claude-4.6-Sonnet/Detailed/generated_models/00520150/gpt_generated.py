
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    length = 0.75
    width = 0.75
    height = 0.1875

    # Thickness of the L-shape arms
    thickness = length / 3  # ~0.25 units

    # Create the L-shape profile using a closed wire on the XY plane
    # The L-shape is defined by its outer boundary:
    # Starting at origin, going clockwise:
    #   (0,0) -> (length, 0) -> (length, thickness) -> (thickness, thickness)
    #   -> (thickness, width) -> (0, width) -> (0, 0)

    l_shape = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(length, 0)
        .lineTo(length, thickness)
        .lineTo(thickness, thickness)
        .lineTo(thickness, width)
        .lineTo(0, width)
        .close()
        .extrude(height)
    )

    # Center the result at the origin
    bb = l_shape.val().BoundingBox()
    cx = (bb.xmin + bb.xmax) / 2
    cy = (bb.ymin + bb.ymax) / 2
    cz = (bb.zmin + bb.zmax) / 2

    final_result = l_shape.translate((-cx, -cy, -cz))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520150/gpt_generated.stl")