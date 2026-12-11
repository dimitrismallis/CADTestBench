
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    block_length = 0.990099
    block_width = 0.415842
    block_height = 0.990099
    
    hole_diameter = 0.471867
    hole_radius = hole_diameter / 2
    
    pipe_outer_diameter = 0.517113
    pipe_outer_radius = pipe_outer_diameter / 2
    pipe_height = 0.334158
    
    # Create the square block
    block = (
        cq.Workplane("XY")
        .box(block_length, block_width, block_height)
    )
    
    # Create circular hole (negative extrusion) from top surface through the block
    block_with_hole = (
        block
        .faces(">Z").workplane()
        .circle(hole_radius)
        .cutBlind(-block_height)
    )
    
    # Create the hollow pipe (annulus) on top of the block
    # The annulus has inner radius = hole_radius, outer radius = pipe_outer_radius
    pipe = (
        block_with_hole
        .faces(">Z").workplane()
        .circle(pipe_outer_radius)
        .circle(hole_radius)
        .extrude(pipe_height)
    )
    
    # Apply translation: (0, -0.207921, 0.025308)
    # CadQuery translate moves the entire assembly
    result = pipe.translate((0, -0.207921, 0.025308))
    
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681399/gpt_generated.stl")