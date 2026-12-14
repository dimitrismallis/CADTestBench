import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    base_width = 60    # X direction (longer side)
    base_height = 30   # Y direction (shorter side)
    thickness = 10     # Z direction (extrude height)

    # Cutout parameters
    cutout_width = base_width * 2 / 3
    cutout_height = 20  # Less than base_height to not reach the bottom

    # Create the base block
    base = (
        cq.Workplane("XY")
        .rect(base_width, base_height)
        .extrude(thickness)
    )

    # Create the cutout rectangle, centered along X, starting from top edge (Y = +base_height/2)
    cutout = (
        base.faces(">Z")
        .workplane(origin=(0, base_height/2, 0))
        .center(0, -cutout_height/2)
        .rect(cutout_width, cutout_height)
        .cutBlind(-thickness)
    )

    return cutout

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00682073/gpt_generated.stl')