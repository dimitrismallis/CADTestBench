
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define block dimensions
    block_length = 80   # mm
    block_width  = 40   # mm
    block_height = 20   # mm

    # Cylinder dimensions
    cyl_diameter = block_length / 4   # 1/4th of the length = 20mm
    cyl_radius   = cyl_diameter / 2   # 10mm
    cyl_height   = 30                 # mm

    # Create the rectangular block
    block = (
        cq.Workplane("XY")
        .rect(block_length, block_width)
        .extrude(block_height)
    )

    # Create the cylinder on top of the block
    # The top face of the block is at Z = block_height (since box is centered at Z=block_height/2)
    cylinder = (
        cq.Workplane("XY")
        .workplane(offset=block_height)          # move workplane to top of block
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Combine block and cylinder
    result = block.union(cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681754/gpt_generated.stl")