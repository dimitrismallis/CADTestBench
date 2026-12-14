
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    block_size = 40       # Square block side length (mm)
    block_height = 30     # Height of the square block (mm)
    hole_radius = 8       # Radius of the circular hole (mm)
    pipe_outer_radius = 11  # Outer radius of the pipe/annulus (mm)
    pipe_height = 27      # Height of the pipe extrusion (slightly less than block height)

    # Step 1: Create the square block
    block = (
        cq.Workplane("XY")
        .rect(block_size, block_size)
        .extrude(block_height)
    )

    # Step 2: Create a circular hole through the center of the top face
    block_with_hole = (
        block
        .faces(">Z").workplane()
        .circle(hole_radius)
        .cutBlind(-block_height)  # Cut all the way through
    )

    # Step 3: Sketch an annulus on the top face of the square block
    # Inner radius = hole_radius, outer radius = pipe_outer_radius
    # Extrude upward to form the hollow pipe
    result = (
        block_with_hole
        .faces(">Z").workplane()
        .circle(pipe_outer_radius)   # Outer circle of annulus
        .circle(hole_radius)         # Inner circle of annulus (same as hole)
        .extrude(pipe_height)        # Extrude upward to form the pipe
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681399/gpt_generated.stl")