
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base_w = 80.0     # width of the base step (X direction in profile)
    base_h = 30.0     # height of the base step (Z direction in profile)
    top_w  = 45.0     # width of the upper step
    top_h  = 20.0     # height of the upper step
    depth  = 60.0     # extrusion depth (Y direction)

    # Build a connected 2D side profile in the XZ plane:
    # Base rectangle from x=[-base_w/2, +base_w/2], z=[0, base_h]
    # Top rectangle centered, sitting on base: z=[base_h, base_h+top_h]
    profile = (
        cq.Workplane("XZ")
        .rect(base_w, base_h, centered=True)                 # base step
        .center(0, base_h / 2 + top_h / 2)                   # move up to place top step
        .rect(top_w, top_h, centered=True)                   # top step
        .union()                                             # ensure a single connected profile
    )

    # Extrude the profile to create the 3D pedestal (along +Y from the XZ plane)
    final_result = profile.extrude(depth, both=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00671873/gpt_generated.stl")