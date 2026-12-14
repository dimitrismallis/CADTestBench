import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions in mm
    outer_length = 60.0
    outer_width = 60.0
    height = 750.0
    padding = 4.5
    inner_length = outer_length - 2 * padding
    inner_width = outer_width - 2 * padding

    # Create the outer box
    pipe = (
        cq.Workplane("XY")
        .box(outer_length, outer_width, height, centered=True)
        # Hollow out the center with a centered cut
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(inner_length, inner_width, centered=True)
        .cutBlind(-height)
    )
    return pipe

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670259/gpt_generated.stl')