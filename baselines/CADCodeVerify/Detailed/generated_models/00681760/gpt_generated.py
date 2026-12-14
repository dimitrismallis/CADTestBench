import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    rect_length = 0.525
    rect_width = 0.75
    rect_height = 0.1125

    trap_long_base = rect_length
    trap_short_base = 0.3
    trap_height = rect_height
    trap_extrude = rect_width

    # 1. Create the rectangular block, centered at (0,0,rect_height/2)
    block = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height, centered=(True, True, False))
        .translate((0, 0, 0))  # base at Z=0
    )

    # Trapezium vertices (in XZ, at y = -rect_width/2):
    x1 = -trap_short_base/2
    x2 = trap_short_base/2
    z1 = 0
    x3 = -trap_long_base/2
    x4 = trap_long_base/2
    z2 = trap_height

    # 2. Create the first trapezoidal prism (front)
    trapezoid_front = (
        cq.Workplane("XZ", origin=(0, -rect_width/2, 0))
        .moveTo(x1, z1)
        .lineTo(x2, z1)
        .lineTo(x4, z2)
        .lineTo(x3, z2)
        .close()
        .extrude(trap_extrude)
    )

    # 3. Create the second trapezoidal prism (back, mirrored along Y)
    trapezoid_back = (
        cq.Workplane("XZ", origin=(0, rect_width/2, 0))
        .moveTo(x1, z1)
        .lineTo(x2, z1)
        .lineTo(x4, z2)
        .lineTo(x3, z2)
        .close()
        .extrude(-trap_extrude)
    )

    # 4. Combine the block and both trapezoidal prisms
    result = block.union(trapezoid_front).union(trapezoid_back)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681760/gpt_generated.stl')