
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    block_len = 0.990099
    block_wid = 0.415842
    block_h   = 0.990099

    hole_d    = 0.471867
    pipe_od   = 0.517113
    pipe_h    = 0.334158

    translate_vec = (0.0, -0.207921, 0.025308)

    # Square block
    block = (
        cq.Workplane("XY")
        .box(block_len, block_wid, block_h, centered=True)
    )

    # Through-hole from the top face (negative extrusion / cut)
    block_with_hole = (
        block
        .faces(">Z").workplane()
        .circle(hole_d / 2.0)
        .cutBlind(-block_h)  # cut down through entire block
    )

    # Hollow pipe (annulus) extruded up from the same top face
    pipe = (
        block_with_hole
        .faces(">Z").workplane()
        .circle(pipe_od / 2.0)
        .circle(hole_d / 2.0)
        .extrude(pipe_h)
    )

    final_result = pipe.translate(translate_vec)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00681399/gpt_generated.stl")