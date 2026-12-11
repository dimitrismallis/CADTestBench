import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    base_length = 0.9375    # Length is less than width (should be width)
    base_width = 1.5        # Width is greater than length (should be length)
    base_height = 0.375

    l_arm_short = 0.234375
    l_arm_height = 0.328125
    l_arm_long = base_length  # The long arm uses the base length

    l_thickness = l_arm_short  # The thickness of the L is the short arm length

    # Create the base block, centered at (0,0,0)
    # Corrected: base_length is now the longer side (1.5), base_width is the shorter (0.9375)
    base = cq.Workplane("XY").box(base_width, base_length, base_height, centered=True)

    # L shape points (starting at (0,0), bottom left of L)
    l_points = [
        (0, 0),
        (l_arm_long, 0),
        (l_arm_long, l_thickness),
        (l_thickness, l_thickness),
        (l_thickness, l_arm_height),
        (0, l_arm_height)
    ]

    # Place the L-sketch on the top face, aligned to the (-X, -Y) corner
    # The top face center is at (0,0,base_height/2)
    # The (-X, -Y) corner is at:
    #   x = -base_width/2
    #   y = -base_length/2
    l_origin = (-base_width/2, -base_length/2, base_height/2)

    # Extrude the L upwards (let's use the same height as l_arm_height for the L block)
    l_extrude_height = l_arm_height

    l_block = (
        cq.Workplane("XY", origin=l_origin)
        .sketch()
        .polygon(l_points)
        .finalize()
        .extrude(l_extrude_height)
    )

    # Combine base and L block
    result = base.union(l_block)

    # Center the whole structure vertically by translating up by half the base height
    result = result.translate((0, 0, base_height/2))

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998012/gpt_generated.stl')