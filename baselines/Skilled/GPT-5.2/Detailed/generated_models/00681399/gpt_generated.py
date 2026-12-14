
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    block_len = 0.990099
    block_wid = 0.415842
    block_h   = 0.990099

    hole_d    = 0.471867
    pipe_od   = 0.517113
    pipe_h    = 0.334158

    translate_vec = (0.0, -0.207921, 0.025308)

    # --- Build block ---
    block = (
        cq.Workplane("XY")
        .rect(block_len, block_wid)
        .extrude(block_h)
    )

    # --- Cut central hole from top face ---
    with_hole = (
        block
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    # --- Add hollow pipe (annulus) on the same top face ---
    pipe = (
        with_hole
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(pipe_od / 2.0)
        .circle(hole_d / 2.0)   # inner circle (same as hole)
        .extrude(pipe_h)
    )

    # --- Translate entire assembly as requested ---
    final_result = pipe.translate(translate_vec)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681399/gpt_generated.stl")