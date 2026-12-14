
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    block_length = 0.5
    block_width = 0.5
    block_height = 0.633333

    cyl_height = 0.116667
    cyl_diameter = 0.316667
    cyl_radius = cyl_diameter / 2

    cavity_length = 0.411666
    cavity_width = 0.411666
    cavity_depth = 0.533333
    cavity_recess = 0.05  # bottom of cavity is recessed 0.05 from bottom of block

    # Create the rectangular block centered at origin (Z from -block_height/2 to +block_height/2)
    block = cq.Workplane("XY").box(block_length, block_width, block_height)

    # Add cylinder on top of the block
    # Top face is at Z = block_height/2
    block = (
        block
        .faces(">Z")
        .workplane()
        .circle(cyl_radius)
        .extrude(cyl_height)
    )

    # Create the cavity from the bottom
    # The cavity is centered on the bottom face
    # cavity_recess = 0.05 means the bottom of the cavity is 0.05 above the bottom of the block
    # So the cavity starts at the bottom face and goes up by cavity_depth
    # But the bottom of the cavity is recessed by 0.05 from the bottom surface
    # This means the cavity doesn't go all the way to the bottom - there's a 0.05 floor
    # Actually "recessed from the bottom surface by 0.05" means the cavity bottom is 0.05 above the block bottom
    # So we cut from the bottom face inward by (cavity_depth - cavity_recess) ... 
    # Wait: cavity depth is 0.533333, recess is 0.05
    # The cavity opens at the bottom, goes up cavity_depth, but the actual bottom of the cavity
    # is 0.05 from the block bottom. So the cut depth from the bottom face = cavity_depth - cavity_recess
    # No - let's re-read: "hollow out from the bottom", "depth of 0.533333", "bottom of cavity recessed from bottom surface by 0.05"
    # The cavity bottom is 0.05 above the block's bottom surface
    # So the cavity extends from 0.05 above the bottom to 0.05 + cavity_depth... but that would exceed the block
    # More likely: the cavity is cut from the bottom, depth = cavity_depth, but there's a thin floor of 0.05
    # So actual cut depth = cavity_depth - cavity_recess = 0.533333 - 0.05 = 0.483333
    # The cavity starts at the bottom face and goes up 0.483333, leaving a 0.05 floor

    cut_depth = cavity_depth - cavity_recess  # 0.483333

    # The block bottom face is at Z = -block_height/2
    # We cut from the bottom face upward
    block = (
        block
        .faces("<Z")
        .workplane()
        .rect(cavity_length, cavity_width)
        .cutBlind(cut_depth)
    )

    # Now translate so the base of the rectangle aligns with the ground plane (Z=0)
    # Currently the block bottom is at Z = -block_height/2
    # We need to move everything up by block_height/2
    block = block.translate((0, 0, block_height / 2))

    return block

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00520726/gpt_generated.stl")