
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    cyl_height = 0.325804
    cyl_diam   = 0.651607
    cyl_rad    = cyl_diam / 2.0

    blk_width_y  = 0.201998   # narrow width
    blk_height_z = 0.065161   # very short height
    blk_length_x = 0.839006   # longer than cylinder diameter

    # Small placement tweaks ("margins") to match "slightly raised" and "from one sector"
    raise_margin = 0.002      # lift block slightly above cylinder top
    radial_margin = 0.000     # how far to push block outward from cylinder side

    # --- Base cylinder (short, wide) ---
    base = cq.Workplane("XY").cylinder(cyl_height, cyl_rad)

    # --- Rectangular block added from a sector of the curved surface ---
    # Place the block so it is:
    # - centered in Y
    # - centered in X (block centered on cylinder axis in X)
    # - sitting slightly above the top face
    # - shifted in +Y so it protrudes from one "sector" of the cylinder's curved surface
    #
    # For a centered box, its bottom is at z = center_z - blk_height/2.
    # We want bottom at (cyl_height/2 + raise_margin).
    blk_center_z = (cyl_height / 2.0) + raise_margin + (blk_height_z / 2.0)

    # Shift in +Y so the inner face is approximately tangent to the cylinder OD.
    # Inner face y = center_y - blk_width/2  ~= cyl_rad + radial_margin
    blk_center_y = (cyl_rad + radial_margin) + (blk_width_y / 2.0)

    block = (
        cq.Workplane("XY")
        .box(blk_length_x, blk_width_y, blk_height_z, centered=True)
        .translate((0.0, blk_center_y, blk_center_z))
    )

    final_result = base.union(block)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00689273/gpt_generated.stl")