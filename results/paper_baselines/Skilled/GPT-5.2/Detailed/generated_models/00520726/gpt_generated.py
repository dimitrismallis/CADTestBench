
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    block_l = 0.5
    block_w = 0.5
    block_h = 0.633333

    cyl_h = 0.116667
    cyl_d = 0.316667
    cyl_r = cyl_d / 2.0

    cav_l = 0.411666
    cav_w = 0.411666
    cav_depth = 0.533333
    cav_recess_from_bottom = 0.05  # cavity bottom is 0.05 above the block bottom

    # Sanity: ensure cavity fits within block height with the requested recess
    # cavity top will start at z = -block_h/2 + cav_recess_from_bottom + cav_depth
    # which should be <= +block_h/2
    # (not strictly required, but helps avoid invalid geometry)
    # assert cav_recess_from_bottom + cav_depth <= block_h

    # --- Base block (centered at origin initially) ---
    result = cq.Workplane("XY").box(block_l, block_w, block_h, centered=True)

    # --- Add top cylinder, centered on top face ---
    result = (
        result
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(cyl_r)
        .extrude(cyl_h, combine=True)
    )

    # --- Bottom cavity: centered on bottom face, leaving 0.05 material at the bottom ---
    # Create a rectangular cut that starts at the bottom face and goes up (cav_depth),
    # then shift it upward by cav_recess_from_bottom so the cut does not reach the bottom.
    result = (
        result
        .faces("<Z").workplane(centerOption="CenterOfMass")
        .transformed(offset=cq.Vector(0, 0, cav_recess_from_bottom))
        .rect(cav_l, cav_w)
        .cutBlind(cav_depth)
    )

    # --- Translate so the base of the rectangle (block bottom) lies on Z=0 ground plane ---
    # Since the block was centered at origin, its bottom is at z = -block_h/2.
    # Move up by +block_h/2.
    final_result = result.translate((0, 0, block_h / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520726/gpt_generated.stl")