
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Trapezoid dimensions
    base_length = 0.495408    # bottom edge length
    top_length  = 0.148743    # top edge length
    trap_height = 0.233091    # height of the trapezoid (in Y direction)
    extrude_width = 0.744939  # extrusion depth (in Z direction)

    # Calculate the horizontal offset so the trapezoid is symmetric (isosceles)
    # The trapezoid is centered: bottom from -base/2 to +base/2,
    # top from -top/2 to +top/2, both centered on X=0
    half_base = base_length / 2.0
    half_top  = top_length  / 2.0

    # Define the four corners of the trapezoid in the XY plane (centered)
    # Bottom-left, Bottom-right, Top-right, Top-left
    bottom_y = -trap_height / 2.0
    top_y    =  trap_height / 2.0

    p1 = (-half_base, bottom_y)  # bottom-left
    p2 = ( half_base, bottom_y)  # bottom-right
    p3 = ( half_top,  top_y)     # top-right
    p4 = (-half_top,  top_y)     # top-left

    # Build the trapezoid profile using the Fluent API
    trapezoid_profile = (
        cq.Workplane("XY")
        .moveTo(p1[0], p1[1])
        .lineTo(p2[0], p2[1])
        .lineTo(p3[0], p3[1])
        .lineTo(p4[0], p4[1])
        .close()
    )

    # Extrude the profile along Z to form the prism
    # Center the extrusion in Z by using both=True
    final_result = trapezoid_profile.extrude(extrude_width / 2.0, both=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00985494/gpt_generated.stl")