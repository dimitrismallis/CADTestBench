
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 20.0       # Outer circle radius (mm)
    extrude_height = 5.0      # Extrusion height (mm)
    inner_radius = outer_radius / 2  # Inner hole radius = half of outer

    # Create the base disk by drawing a circle and extruding it
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(extrude_height)
    )

    # Create a circular hole at the center with radius = half of outer radius
    result = (
        result
        .faces(">Z")
        .workplane()
        .hole(inner_radius * 2)  # hole() takes diameter, so multiply radius by 2
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00670817/gpt_generated.stl")