
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Overall width (X) and depth (extrusion along Y)
    base_w = 90.0
    depth = 60.0

    # Step heights (Z)
    h1 = 20.0
    h2 = 15.0
    h3 = 10.0

    # Step widths (X) for each level (must be decreasing)
    w1 = base_w
    w2 = 60.0
    w3 = 35.0

    # Build a closed side profile in the XZ plane (Y=0), then extrude along +Y
    # Profile is a 3-step "stair" pedestal centered about X=0, starting at Z=0.
    x1 = w1 / 2.0
    x2 = w2 / 2.0
    x3 = w3 / 2.0

    z0 = 0.0
    z1 = h1
    z2 = h1 + h2
    z3 = h1 + h2 + h3

    profile_pts = [
        (-x1, z0),  # bottom-left
        ( x1, z0),  # bottom-right
        ( x1, z1),  # up to top of base
        ( x2, z1),  # in to step 2 right edge
        ( x2, z2),  # up to top of step 2
        ( x3, z2),  # in to step 3 right edge
        ( x3, z3),  # up to top of step 3
        (-x3, z3),  # across top
        (-x3, z2),  # down to top of step 2
        (-x2, z2),  # out to step 2 left edge
        (-x2, z1),  # down to top of base
        (-x1, z1),  # out to base left edge
    ]

    result = (
        cq.Workplane("XZ")
        .polyline(profile_pts)
        .close()
        .extrude(depth)  # extrudes along +Y from the XZ plane
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00682075/gpt_generated.stl")