
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions (in meters, but CadQuery uses mm by default;
    # here we treat the values as the working unit directly)
    base_width  = 0.767871   # wider bottom edge
    top_width   = 1.04978    # wider top edge
    height      = 0.576632   # height of the trapezoid cross-section
    length      = 0.012814   # extrusion depth (thickness)

    # Build the isosceles trapezoid profile in the XY plane.
    # The trapezoid is centered at the origin.
    # Bottom edge (base_width) centered on X axis at y = -height/2
    # Top  edge (top_width)  centered on X axis at y = +height/2
    half_base = base_width / 2.0
    half_top  = top_width  / 2.0
    half_h    = height / 2.0

    # Four vertices of the trapezoid (counter-clockwise)
    pts = [
        (-half_base, -half_h),   # bottom-left
        ( half_base, -half_h),   # bottom-right
        ( half_top,   half_h),   # top-right
        (-half_top,   half_h),   # top-left
    ]

    # Create the 2D profile using the Fluent API
    trapezoid_profile = (
        cq.Workplane("XY")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .lineTo(pts[3][0], pts[3][1])
        .close()
    )

    # Extrude along Z by the length (thickness), centered about Z=0
    half_len = length / 2.0
    solid = trapezoid_profile.extrude(length)

    # The extrude goes from Z=0 to Z=length; translate to center it at Z=0
    solid = solid.translate((0, 0, -half_len))

    # Rotate so the extrusion axis aligns with Y (length along Y),
    # trapezoid cross-section in the XZ plane — a common "proper orientation"
    # for a trapezoid beam/slab: rotate -90° about the X axis.
    solid = solid.rotate((0, 0, 0), (1, 0, 0), -90)

    # Final translation to ensure the object sits on the XY plane (Z >= 0)
    # After rotation the trapezoid height is now along Z; shift up by half_h
    solid = solid.translate((0, 0, half_h))

    return solid

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00520570/gpt_generated.stl")