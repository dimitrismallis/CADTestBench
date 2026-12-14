
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Triangle dimensions
    length = 1.5
    width = 0.73113
    depth = 0.00472

    # Define an obtuse scalene triangle with one angle facing upward.
    # We'll place the base along the bottom and have the apex pointing up.
    # To make it scalene and obtuse, we offset the apex horizontally.
    
    # Base vertices: left and right along X axis, centered at origin
    base_left  = (-length / 2, -width / 2)
    base_right = ( length / 2, -width / 2)
    
    # Apex: shifted horizontally to create a scalene, obtuse triangle
    # Offset the apex so the triangle is clearly scalene and obtuse
    apex_x_offset = length * 0.25  # shift apex to make it scalene
    apex = (apex_x_offset, width / 2)

    # Build the triangle profile using lineTo and close
    result = (
        cq.Workplane("XY")
        .moveTo(base_left[0], base_left[1])
        .lineTo(base_right[0], base_right[1])
        .lineTo(apex[0], apex[1])
        .close()
        .extrude(depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00005721/gpt_generated.stl")