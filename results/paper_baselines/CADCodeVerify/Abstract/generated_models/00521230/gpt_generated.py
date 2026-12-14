import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    cyl_d = 10.0
    cyl_h = 100.0
    hole_d = 8.0

    # Create main cylinder
    result = cq.Workplane("XY").cylinder(cyl_h, cyl_d/2)

    # Hole positions (all holes go through the cylinder along X axis)
    hole_offset = 2.0  # distance from end

    # Top hole (near +Z end, centered)
    result = (
        result
        .workplane(offset=cyl_h/2 - hole_offset)
        .center(0, 0)
        .hole(hole_d, cyl_d*2)
    )
    # Bottom holes (near -Z end, at different distances from center)
    bottom_z = -(cyl_h/2 - hole_offset)
    bottom_offset_1 = 2.0  # closer to center
    bottom_offset_2 = 4.0  # farther from center

    # First bottom hole (closer to center)
    result = (
        result
        .workplane(offset=bottom_z)
        .center(bottom_offset_1, 0)
        .hole(hole_d, cyl_d*2)
    )
    # Second bottom hole (farther from center)
    result = (
        result
        .workplane(offset=bottom_z)
        .center(bottom_offset_2, 0)
        .hole(hole_d, cyl_d*2)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00521230/gpt_generated.stl')