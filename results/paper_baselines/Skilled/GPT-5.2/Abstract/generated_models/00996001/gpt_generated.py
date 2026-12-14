
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # U-profile dimensions (in XY sketch, extruded along +Z)
    inner_width = 40.0          # clear span between legs (X direction)
    leg_height = 30.0           # height of legs (Y direction)
    top_thickness = 6.0         # thickness of the horizontal section (Y direction)
    leg_width = 2.0 * top_thickness  # upright columns are twice the width of horizontal section

    extrude_depth = 20.0        # table depth (Z direction)

    hole_d = 6.0                # small circular hole diameter

    # Derived
    outer_width = inner_width + 2.0 * leg_width
    outer_height = leg_height + top_thickness

    # --- Build U-shaped profile (a "U" open at the bottom) ---
    # Create outer rectangle then subtract inner rectangle that reaches the bottom,
    # leaving a top bar and two legs.
    u_profile = (
        cq.Workplane("XY")
        .rect(outer_width, outer_height)
        .rect(inner_width, leg_height)  # centered; removes lower interior, leaving top thickness
        .extrude(extrude_depth)
    )

    # --- Drill hole through the horizontal top surface (centered) ---
    # The top surface is the face at maximum Y (since the U is in XY and extruded in Z).
    final_result = (
        u_profile
        .faces(">Y").workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996001/gpt_generated.stl")