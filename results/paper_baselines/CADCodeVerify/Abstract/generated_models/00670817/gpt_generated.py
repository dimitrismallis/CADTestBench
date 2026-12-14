import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    outer_radius = 20
    thickness = 3
    hole_radius = outer_radius / 2

    # Create the main solid disk and add a central hole
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(thickness)
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(2 * hole_radius, thickness)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00670817/gpt_generated.stl')