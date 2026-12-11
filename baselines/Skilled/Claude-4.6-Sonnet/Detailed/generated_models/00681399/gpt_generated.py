
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    block_length = 0.990099
    block_width = 0.415842
    block_height = 0.990099

    hole_diameter = 0.471867
    hole_radius = hole_diameter / 2

    pipe_outer_diameter = 0.517113
    pipe_outer_radius = pipe_outer_diameter / 2

    pipe_height = 0.334158

    translation = (0, -0.207921, 0.025308)

    # Step 1: Create the square block
    block = (
        cq.Workplane("XY")
        .rect(block_length, block_width)
        .extrude(block_height)
    )

    # Step 2: Create the circular hole (negative extrusion) from the top face
    block = (
        block
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutBlind(-block_height)
    )

    # Step 3: Sketch the annulus on the top face and extrude upward
    pipe = (
        block
        .faces(">Z")
        .workplane()
        .circle(pipe_outer_radius)
        .circle(hole_radius)
        .extrude(pipe_height)
    )

    # Step 4: Translate the entire assembly
    final_result = pipe.translate(translation)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00681399/gpt_generated.stl")