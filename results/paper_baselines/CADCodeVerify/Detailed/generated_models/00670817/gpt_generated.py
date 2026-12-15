import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    outer_diameter = 1.5
    height = 0.113636
    hole_diameter = 0.738636

    # Create the solid cylinder
    result = (
        cq.Workplane("XY")
        .circle(outer_diameter / 2)
        .extrude(height)
    )

    # Add a single circular through hole at the center
    result = (
        result
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(hole_diameter, height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670817/gpt_generated.stl')