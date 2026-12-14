
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    block_size = 40.0      # square side length
    block_height = 20.0    # square block extrusion height

    hole_diam = 16.0       # circular hole diameter through the block
    pipe_wall = 2.0        # annulus wall thickness (radial)
    pipe_height = 18.0     # "almost the same amount as the square"

    inner_r = hole_diam / 2.0
    outer_r = inner_r + pipe_wall

    # --- Square block ---
    result = (
        cq.Workplane("XY")
        .rect(block_size, block_size)
        .extrude(block_height)
    )

    # --- Circular hole (negative extrusion / cut) from the top face ---
    result = (
        result
        .faces(">Z").workplane()
        .circle(inner_r)
        .cutBlind(-block_height)  # cut down through the block
    )

    # --- Annulus (pipe) on the top face, inner diameter matches the hole ---
    result = (
        result
        .faces(">Z").workplane()
        .circle(outer_r)
        .circle(inner_r)
        .extrude(pipe_height)     # extrude the annulus upward
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681399/gpt_generated.stl")