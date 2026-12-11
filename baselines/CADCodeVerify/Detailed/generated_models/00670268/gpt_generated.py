import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    large_d = 0.470339
    large_h = 0.75
    large_r = large_d / 2

    small_d = 0.152542
    small_h = 0.082627
    small_r = small_d / 2

    third_d = 0.075981
    third_h = 0.190678
    third_r = third_d / 2

    padding = 0.247881

    # Move the small cylinder closer to the edge of the main cylinder base using padding
    offset_y = large_r - padding - small_r

    # Create main large cylinder
    base = cq.Workplane("XY").cylinder(large_h, large_r)

    # Add small cylinder on bottom face, offset in Y
    small_cyl = (
        cq.Workplane("XY")
        .center(0, offset_y)
        .workplane(offset=-large_h/2)
        .cylinder(small_h, small_r)
    )

    # Add third cylinder, concentric with small cylinder, protruding further
    third_cyl = (
        cq.Workplane("XY")
        .center(0, offset_y)
        .workplane(offset=-large_h/2 - small_h)
        .cylinder(third_h, third_r)
    )

    # Combine all
    result = base.union(small_cyl).union(third_cyl)

    # Rotate the entire assembly by -90 degrees around Y axis
    result = result.rotate((0,0,0), (0,1,0), -90)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00670268/gpt_generated.stl')