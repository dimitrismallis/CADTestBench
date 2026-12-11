
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    block_size = 40.0      # square side length
    block_height = 20.0    # block thickness (Z)

    hole_d = 14.0          # through-hole diameter in the block

    pipe_wall = 2.0        # radial wall thickness of the annulus/pipe
    pipe_od = hole_d + 2.0 * pipe_wall

    pipe_height = block_height * 0.9  # "almost the same amount as the square"

    # --- Base square block ---
    base = (
        cq.Workplane("XY")
        .rect(block_size, block_size)
        .extrude(block_height)
    )

    # --- Circular hole (negative extrusion from top face) ---
    with_hole = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(hole_d / 2.0)
        .cutThruAll()
    )

    # --- Annulus (pipe) on the top surface, inner diameter matches the hole ---
    pipe = (
        with_hole
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(pipe_od / 2.0)
        .circle(hole_d / 2.0)   # second circle makes an annulus
        .extrude(pipe_height)
    )

    final_result = pipe
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00681399/gpt_generated.stl")