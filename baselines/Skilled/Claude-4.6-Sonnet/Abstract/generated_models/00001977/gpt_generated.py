
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define triangle vertices (equilateral triangle centered at origin)
    side_length = 50.0
    extrude_height = 20.0

    # Calculate vertices of an equilateral triangle centered at origin
    r = side_length / math.sqrt(3)  # circumradius

    # Three vertices at 120° apart, starting from top
    p1 = (r * math.cos(math.radians(90)),  r * math.sin(math.radians(90)))
    p2 = (r * math.cos(math.radians(210)), r * math.sin(math.radians(210)))
    p3 = (r * math.cos(math.radians(330)), r * math.sin(math.radians(330)))

    # Draw the triangle profile and extrude it
    result = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .close()
        .extrude(extrude_height)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00001977/gpt_generated.stl")