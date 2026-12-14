import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    height = 0.75
    inner_d = 0.046741
    # Increased wall thickness for a noticeably thicker outer wall
    wall_thickness = 0.08
    outer_d = inner_d + 2 * wall_thickness
    outer_r = outer_d / 2
    inner_r = inner_d / 2

    # Create the outer cylinder
    outer = cq.Workplane("XY").cylinder(height, outer_r)
    # Create the inner cylinder (for subtraction)
    inner = cq.Workplane("XY").cylinder(height, inner_r)
    # Subtract inner from outer to make it hollow
    hollow = outer.cut(inner)
    # Translate along Z by half the height to center vertically
    result = hollow.translate((0, 0, height / 2))
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00008138/gpt_generated.stl')