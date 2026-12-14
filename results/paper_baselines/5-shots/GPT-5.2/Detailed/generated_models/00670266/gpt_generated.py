
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 1.08869
    width = 0.870954
    thickness = 0.108869

    top_fillet = 0.217746

    hole_d = 0.195965
    hole_r = hole_d / 2.0

    # Hole placement:
    # "centered just below the top edges" -> place the hole center at y = +width/2 - top_fillet
    # "offset of 0.228625 units from the left edge" -> from left edge (x = -length/2) to hole center
    x_from_left = 0.228625
    hole_x = -length / 2.0 + x_from_left
    hole_y = width / 2.0 - top_fillet

    tag = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # Fillet only the top edges of the solid
    tag = tag.edges(">Z").fillet(top_fillet)

    # Circular cutout through the tag
    tag = (
        tag.faces(">Z")
        .workplane()
        .center(hole_x, hole_y)
        .hole(hole_d)
    )

    return tag

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670266/gpt_generated.stl")