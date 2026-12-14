import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    block_length = 0.5
    block_width = 0.5
    block_height = 0.633333

    cyl_height = 0.116667
    cyl_diameter = 0.316667
    cyl_radius = cyl_diameter / 2

    cavity_length = 0.411666
    cavity_width = 0.411666
    cavity_depth = 0.533333
    cavity_recess = 0.05  # distance from bottom surface to bottom of cavity

    # Create the main block
    block = cq.Workplane("XY").box(block_length, block_width, block_height, centered=True)

    # Add the cylinder on top, centered
    block = (
        block
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Hollow out the cavity from the bottom, centered, with a 0.05 unit recess
    # The top of the cavity is at (bottom surface + cavity_recess)
    cavity_top_z = -block_height / 2 + cavity_recess + cavity_depth / 2
    cavity = (
        cq.Workplane("XY")
        .center(0, 0)
        .box(cavity_length, cavity_width, cavity_depth, centered=True)
        .translate((0, 0, cavity_top_z))
    )

    # Subtract the cavity from the block + cylinder
    result = block.cut(cavity)

    # Translate the model so the base of the rectangle is at Z=0
    # The original block is centered at Z=0, so its base is at -block_height/2
    result = result.translate((0, 0, block_height / 2))

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00520726/gpt_generated.stl')