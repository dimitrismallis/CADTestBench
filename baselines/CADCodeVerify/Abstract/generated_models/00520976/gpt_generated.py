import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    base_size = 40
    base_height = 10
    cutout_size = base_size / 5

    # Create the base square and extrude
    base = cq.Workplane("XY").rect(base_size, base_size).extrude(base_height)

    # Position for the smaller square at the top-right corner (so their top-right corners coincide)
    cutout_x = (base_size / 2) - (cutout_size / 2)
    cutout_y = (base_size / 2) - (cutout_size / 2)

    # Move the center to the top-right corner, then shift back by half the cutout size
    cutout_center_x = (base_size / 2) - (cutout_size / 2)
    cutout_center_y = (base_size / 2) - (cutout_size / 2)

    # Cut the smaller square from the top face
    result = (
        base.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .center(cutout_center_x, cutout_center_y)
        .rect(cutout_size, cutout_size)
        .cutBlind(-base_height)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520976/gpt_generated.stl')