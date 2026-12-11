import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    cyl_d = 40
    cyl_h = 60
    cut_d = cyl_d * 0.25
    cut_h = cyl_h * 0.25

    # Main cylinder
    result = cq.Workplane("XY").cylinder(cyl_h, cyl_d/2)

    # Cylinder to cut: positioned at the top, centered on the top face
    cut_cyl = (
        cq.Workplane("XY")
        .cylinder(cut_h, cut_d/2)
        .translate((0, 0, cyl_h - cut_h/2))
    )

    # Subtract the cut cylinder from the main cylinder
    result = result.cut(cut_cyl)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00001615/gpt_generated.stl')