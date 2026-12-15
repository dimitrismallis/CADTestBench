
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_width = 100.0
    rect_height = 80.0
    rect_thickness = 10.0

    large_circle_radius = 20.0

    small_circle_radius = 8.0
    small_circle_offset = 40.0  # distance from center to each small circle

    # Create the base rectangle extruded into a solid box
    result = cq.Workplane("XY").rect(rect_width, rect_height).extrude(rect_thickness)

    # Cut a large circle hole in the center of the top face
    result = (
        result
        .faces(">Z").workplane()
        .circle(large_circle_radius)
        .cutThruAll()
    )

    # Cut two small circle holes: one to the left and one to the right of the large circle
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints([(-small_circle_offset, 0), (small_circle_offset, 0)])
        .circle(small_circle_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00034239/gpt_generated.stl")