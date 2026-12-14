import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_size = 20  # Outer square side length
    inner_size = 16  # Inner square side length (pipe wall thickness = 2mm)
    length = 60      # Length of the pipe (extrusion distance)

    # Create the outer solid
    pipe = (
        cq.Workplane("XZ")
        .rect(outer_size, outer_size)
        .extrude(length)
    )
    # Cut the inner square hole through the entire length, centered
    pipe = (
        pipe.faces(">Y")
        .workplane(centerOption="CenterOfMass")
        .rect(inner_size, inner_size)
        .cutThruAll()
    )
    return pipe

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00037494/gpt_generated.stl')