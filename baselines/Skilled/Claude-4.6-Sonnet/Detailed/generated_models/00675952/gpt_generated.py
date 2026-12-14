
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    base_length = 1.49593
    top_length = 0.910569
    height = 0.382114
    x_shift = 0.026423
    extrude_width = 0.589754

    # The trapezoid is centered and shifted along x-axis by x_shift
    # We'll draw the trapezoid in the XZ plane (so it lies in XZ),
    # then extrude along Y to get the width.
    #
    # Trapezoid vertices (centered, then shifted by x_shift in X):
    # Bottom edge (base_length) at z=0, centered at x=x_shift
    # Top edge (top_length) at z=height, centered at x=x_shift
    #
    # Bottom-left:  x = x_shift - base_length/2, z = 0
    # Bottom-right: x = x_shift + base_length/2, z = 0
    # Top-right:    x = x_shift + top_length/2,  z = height
    # Top-left:     x = x_shift - top_length/2,  z = height

    half_base = base_length / 2.0
    half_top  = top_length  / 2.0

    # Define vertices of the trapezoid in the XZ plane
    # We'll use the XZ workplane so the profile lies in XZ and extrude along Y
    bl_x = x_shift - half_base   # bottom-left x
    br_x = x_shift + half_base   # bottom-right x
    tr_x = x_shift + half_top    # top-right x
    tl_x = x_shift - half_top    # top-left x

    z_bottom = 0.0
    z_top    = height

    # Build the trapezoidal profile on the XZ plane using a closed wire
    # In the XZ workplane, the horizontal axis is X and the vertical axis is Z
    # CadQuery's Workplane("XZ") has x→X, y→Z
    trapezoid_profile = (
        cq.Workplane("XZ")
        .moveTo(bl_x, z_bottom)
        .lineTo(br_x, z_bottom)
        .lineTo(tr_x, z_top)
        .lineTo(tl_x, z_top)
        .close()
    )

    # Extrude along Y (the normal of the XZ plane) by extrude_width
    # Center the extrusion symmetrically about Y=0
    result = trapezoid_profile.extrude(extrude_width / 2.0, both=True)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00675952/gpt_generated.stl")