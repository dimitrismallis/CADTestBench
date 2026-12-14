
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Outer rectangle dimensions
    outer_width = 100
    outer_height = 60
    thickness = 8  # slight extrusion

    # Inner rectangle dimensions (~1/4 area of outer)
    inner_width = outer_width / 2   # 50mm
    inner_height = outer_height / 2  # 30mm

    # Small gap between bottom of inner rectangle and bottom of outer plate
    gap = 5  # mm from the bottom edge

    # The inner rectangle center Y position:
    # Bottom of outer plate is at -outer_height/2 = -30
    # Bottom of inner rect = -outer_height/2 + gap = -30 + 5 = -25
    # Center of inner rect = bottom_of_inner + inner_height/2 = -25 + 15 = -10
    inner_center_y = -outer_height / 2 + gap + inner_height / 2

    # Create the outer plate
    result = (
        cq.Workplane("XY")
        .rect(outer_width, outer_height)
        .extrude(thickness)
    )

    # Cut the inner rectangular hole through the plate
    result = (
        result
        .faces(">Z").workplane()
        .center(0, inner_center_y)
        .rect(inner_width, inner_height)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00684686/gpt_generated.stl")