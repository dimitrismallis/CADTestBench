
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side_length = 30.0      # Length of each side of the rhombus
    angle_deg   = 60.0      # Acute angle of the rhombus (degrees)
    extrude_h   = 10.0      # Extrusion height

    # --- Compute rhombus vertices ---
    # A rhombus with given side length and acute angle.
    # Place it centered at the origin on the XY plane.
    #
    # Vertices (going around):
    #   Right  : ( d1/2,    0  )
    #   Top    : (   0,   d2/2 )
    #   Left   : (-d1/2,    0  )
    #   Bottom : (   0,  -d2/2 )
    #
    # where the diagonals are:
    #   d1 = 2 * side * cos(angle/2)
    #   d2 = 2 * side * sin(angle/2)

    angle_rad = math.radians(angle_deg)
    d1 = 2 * side_length * math.cos(angle_rad / 2)   # longer diagonal
    d2 = 2 * side_length * math.sin(angle_rad / 2)   # shorter diagonal

    half_d1 = d1 / 2
    half_d2 = d2 / 2

    # Vertices in order (right → top → left → bottom)
    v_right  = ( half_d1,       0)
    v_top    = (       0,  half_d2)
    v_left   = (-half_d1,       0)
    v_bottom = (       0, -half_d2)

    # --- Build the rhombus profile using the Fluent API ---
    rhombus_profile = (
        cq.Workplane("XY")
        .moveTo(*v_right)
        .lineTo(*v_top)
        .lineTo(*v_left)
        .lineTo(*v_bottom)
        .close()
    )

    # --- Extrude the profile ---
    final_result = rhombus_profile.extrude(extrude_h)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00038438/gpt_generated.stl")