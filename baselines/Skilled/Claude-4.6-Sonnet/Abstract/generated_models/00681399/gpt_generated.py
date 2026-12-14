
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    square_size   = 40.0   # side length of the square block
    block_height  = 30.0   # height of the square block
    hole_diameter = 20.0   # diameter of the hole through the block
    pipe_wall     = 3.0    # wall thickness of the pipe (annulus width)
    pipe_height   = 26.0   # height of the pipe (slightly less than block_height)

    hole_radius  = hole_diameter / 2.0
    pipe_outer_r = hole_radius + pipe_wall

    # --- Step 1: Square block ---
    block = (
        cq.Workplane("XY")
        .rect(square_size, square_size)
        .extrude(block_height)
    )

    # --- Step 2: Circular hole through the block (negative extrusion) ---
    block = (
        block
        .faces(">Z")
        .workplane()
        .circle(hole_radius)
        .cutBlind(-block_height)   # cut all the way through
    )

    # --- Step 3: Annulus (pipe wall) on top face, extruded upward ---
    # The annulus inner radius matches the hole, outer radius is slightly bigger
    pipe = (
        block
        .faces(">Z")
        .workplane()
        .circle(pipe_outer_r)   # outer circle of annulus
        .circle(hole_radius)    # inner circle (subtracted to form ring)
        .extrude(pipe_height)   # extrude upward
    )

    final_result = pipe
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681399/gpt_generated.stl")