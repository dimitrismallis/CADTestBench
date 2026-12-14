
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_width = 120
    rect_height = 80
    rect_thickness = 10

    large_circle_radius = 25
    small_circle_radius = 8
    small_circle_offset = 50  # distance from center to each small circle

    # Create the rectangular base and extrude it
    result = (
        cq.Workplane("XY")
        .rect(rect_width, rect_height)
        .extrude(rect_thickness)
    )

    # Cut a large circle hole in the center of the top face
    result = (
        result
        .faces(">Z").workplane()
        .circle(large_circle_radius)
        .cutThruAll()
    )

    # Cut a small circle hole to the left of the large circle
    result = (
        result
        .faces(">Z").workplane()
        .center(-small_circle_offset, 0)
        .circle(small_circle_radius)
        .cutThruAll()
    )

    # Cut a small circle hole to the right of the large circle
    result = (
        result
        .faces(">Z").workplane()
        .center(small_circle_offset, 0)
        .circle(small_circle_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00034239/gpt_generated.stl")