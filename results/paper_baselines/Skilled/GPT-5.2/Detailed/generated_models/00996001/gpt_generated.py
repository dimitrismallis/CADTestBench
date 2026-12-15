
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    t = 0.083333                 # thickness of horizontal section
    col_w = 0.416667             # width of each upright column (2x thickness)
    depth_y = 1.0                # unspecified in prompt; choose a reasonable depth
    leg_h = 0.475                # extrusion height in +Z
    hole_d = 0.1375              # hole diameter

    # Overall width in X: left column + gap + right column
    # Choose a reasonable inner gap equal to one column width (unspecified).
    gap = col_w
    total_w = 2 * col_w + gap

    # "U" profile in XY:
    # Outer rectangle: total_w x depth_y
    # Inner cutout: gap x (depth_y - t), positioned so the remaining "bridge" is thickness t at +Y
    u_profile = (
        cq.Workplane("XY")
        .rect(total_w, depth_y)
        .rect(gap, depth_y - t)   # concentric; leaves a top bridge of thickness t
        .extrude(leg_h)
    )

    # Hole at center of the horizontal surface (top face at +Z), centered in X and Y
    # This places the hole at the center of the top face of the solid.
    final_result = (
        u_profile
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00996001/gpt_generated.stl")