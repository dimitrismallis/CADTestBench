
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    big_circle_radius = 50      # radius of the big circle (mm)
    big_circle_height = 20      # extrusion height of the big circle (mm)

    small_circle_radius = 35    # radius of the smaller circle (mm)
    small_circle_height = 15    # extrusion height of the smaller circle (mm)

    # Create the big extruded circle (cylinder) centered at origin
    big_cylinder = (
        cq.Workplane("XY")
        .circle(big_circle_radius)
        .extrude(big_circle_height)
    )

    # Select the top face of the big cylinder, create a workplane there,
    # then draw a slightly smaller circle and extrude it upward
    final_result = (
        big_cylinder
        .faces(">Z")
        .workplane()
        .circle(small_circle_radius)
        .extrude(small_circle_height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00004935/gpt_generated.stl")