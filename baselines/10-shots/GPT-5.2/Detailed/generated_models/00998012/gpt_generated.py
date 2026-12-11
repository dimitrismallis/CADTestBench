
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as given)
    base_len = 0.9375
    base_wid = 1.5
    base_h   = 0.375

    arm_thickness = 0.234375   # "one arm having a length of 0.234375"
    arm_height    = 0.328125   # extrude height for the L block
    long_arm_len  = base_len   # "other arm using the length of the base rectangle"

    # Base block (centered at origin by default)
    base = cq.Workplane("XY").box(base_len, base_wid, base_h)

    # Create L-shaped profile on the top face, aligned to the +X,+Y corner.
    # Use the outer corner of the L at the base block's +X,+Y corner.
    # Construct as union of two rectangles:
    #  - long arm: length = base_len (X direction), thickness = arm_thickness (Y direction)
    #  - short arm: thickness = arm_thickness (X direction), length = base_wid (Y direction)
    x0 = base_len / 2.0
    y0 = base_wid / 2.0

    long_arm = cq.Workplane("XY").rect(long_arm_len, arm_thickness).translate((x0 - long_arm_len/2.0, y0 - arm_thickness/2.0, 0))
    short_arm = cq.Workplane("XY").rect(arm_thickness, base_wid).translate((x0 - arm_thickness/2.0, y0 - base_wid/2.0, 0))
    l_profile = long_arm.union(short_arm)

    # Extrude L-profile from the top face upwards
    l_block = (
        base.faces(">Z")
        .workplane()
        .add(l_profile)
        .extrude(arm_height)
    )

    result = base.union(l_block)

    # "Ensure the entire structure is centered by translating it vertically by half the height of the base block."
    # (This moves the solid upward by base_h/2.)
    final_result = result.translate((0, 0, base_h / 2.0))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00998012/gpt_generated.stl")