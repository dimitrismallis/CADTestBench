import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    length = 0.75
    width = 0.4
    height = 0.2375
    hole_diameter = 0.11875

    # Create the base rectangle and extrude
    result = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(height)
    )

    # Add a centered through hole (pass through entire object)
    result = (
        result
        .faces(">Z")
        .workplane(centerOption="CenterOfBoundBox")
        .hole(hole_diameter, height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670334/gpt_generated.stl')