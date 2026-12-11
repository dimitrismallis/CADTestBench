import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    width = 0.75
    diameter = 0.249945
    z_shift = 0.125404

    # First cylinder (base)
    cyl1 = cq.Workplane("XY").cylinder(width, diameter/2)

    # Second cylinder (to subtract), shifted along Z
    cyl2 = cq.Workplane("XY", origin=(0,0,z_shift)).cylinder(width, diameter/2)

    # Crescent shape by subtraction
    crescent = cyl1.cut(cyl2)

    # Crescent-shaped cutout along the length (side profile)
    # Use a large circle to cut a crescent profile, centered in Y
    cutout_radius = diameter * 0.6
    cutout_offset = diameter * 0.18  # Offset to create crescent profile
    crescent_cutout = (
        cq.Workplane("YZ")
        .center(0, 0)
        .workplane(offset=0)
        .center(-cutout_offset, 0)
        .circle(cutout_radius)
        .extrude(width * 1.2, both=True)
    )
    crescent = crescent.cut(crescent_cutout)

    # Center the crescent by translating -width/2 in Y
    result = crescent.translate((0, -width/2, 0))

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00673733/gpt_generated.stl')