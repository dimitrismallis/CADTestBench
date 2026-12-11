import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    length = 80.0
    width = 20.0
    thickness = 5.0
    hole_d = 4.0
    hole_spacing = 20.0  # horizontal distance between lower holes
    triangle_height = 15.0  # vertical distance from lower holes to top hole

    # Create the base rectangle
    base = cq.Workplane("XY").box(length, width, thickness)

    # Calculate hole positions (centered on plate)
    x0 = 0  # center
    y0 = 0  # center

    # Lower left and right holes (triangle base)
    hole1 = (x0 - hole_spacing/2, y0 - triangle_height/2)
    hole2 = (x0 + hole_spacing/2, y0 - triangle_height/2)
    # Top hole (centered horizontally, above the other two)
    hole3 = (x0, y0 + triangle_height/2)

    # Drill the holes from the top face
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints([hole1, hole2, hole3])
        .hole(hole_d)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996473/gpt_generated.stl')
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00996473/gpt_generated.step')