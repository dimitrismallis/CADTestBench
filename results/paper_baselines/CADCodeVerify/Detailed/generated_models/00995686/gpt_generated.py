import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_d = 0.702675
    wall_thickness = 0.049281
    width = 0.75

    inner_d = outer_d - 2 * wall_thickness
    outer_r = outer_d / 2
    inner_r = inner_d / 2

    # Create hollow cylinder (pipe)
    pipe = (
        cq.Workplane("XY")
        .cylinder(width, outer_r)
        .faces("|Z")
        .shell(-wall_thickness)
    )

    # Create sector-shaped cut (remove 90 degree sector)
    angle = 90  # degrees of sector to remove
    sector = (
        cq.Workplane("XY")
        .transformed(offset=(0,0,0), rotate=(0,0,0))
        .polarArray(outer_r*1.5, 0, angle, 2)
        .rect(outer_r*1.5, width, centered=(False, True))
        .extrude(width)
        .rotate((0,0,0), (0,0,1), -angle/2)
    )

    # Subtract the sector from the pipe
    result = pipe.cut(sector)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00995686/gpt_generated.stl')