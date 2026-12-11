import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    outer_radius = 15
    inner_radius = 12
    length = 100

    # Create hollow cylinder
    cyl = (
        cq.Workplane("XY")
        .cylinder(length, outer_radius)
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutBlind(-length)
    )

    # Semi-circular cutout in the middle (on the side)
    cut_radius = outer_radius
    cut_depth = outer_radius + 2  # ensure it cuts through the wall

    # Create the semi-circular profile on the YZ plane at the center of the cylinder
    semi_circle_cutout = (
        cq.Workplane("YZ", origin=(0, 0, length / 2))
        .moveTo(0, 0)
        .radiusArc((0, cut_radius), cut_radius)
        .lineTo(0, 0)
        .close()
        .extrude(cut_depth * 2, both=True)
    )

    # Cut the semi-circular shape from the cylinder
    result = cyl.cut(semi_circle_cutout)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00520402/gpt_generated.stl')