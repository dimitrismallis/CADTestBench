import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    length = 0.47368
    width = 0.31579
    height = 0.75

    hole_diameter = 0.196206
    hole_radius = hole_diameter / 2
    hole_top_offset = 0.146132  # distance from top surface to top of hole

    slit_width = 0.007895
    slit_depth = 0.196132  # depth from top surface

    # Create the block
    block = cq.Workplane("XY").box(length, width, height, centered=True)

    # Add a circular hole passing vertically through the block near its center,
    # starting below the top face (offset from the top surface)
    hole_depth = height - hole_top_offset
    block_with_hole = (
        block
        .faces(">Z")
        .workplane(offset=-hole_top_offset)
        .center(0, 0)
        .circle(hole_radius)
        .extrude(-hole_depth, combine="cut")
    )

    # Create the slit: from the top of the circular hole to the nearest short edge (width direction)
    slit_length = (width / 2)  # from center to edge

    # The slit is centered on the hole (X=0), and runs from Y=0 (center) to Y=-(width/2) (short edge, negative Y direction)
    # The slit is a thin rectangle, width=slit_width, length=slit_length
    # The slit should be cut from the top surface down to a depth of slit_depth

    block_with_hole_and_slit = (
        block_with_hole
        .faces(">Z")
        .workplane()
        .center(0, -slit_length/2)
        .rect(slit_width, slit_length)
        .extrude(-slit_depth, combine="cut")
    )

    return block_with_hole_and_slit

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034100/gpt_generated.stl')