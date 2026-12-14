
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 0.525   # X dimension
    rect_width  = 0.75    # Y dimension (extrusion depth)
    rect_height = 0.1125  # Z dimension

    trap_long_base  = rect_length  # 0.525 - bottom of trapezoid (attaches to top of rectangle)
    trap_short_base = 0.3          # top of trapezoid
    trap_height     = rect_height  # 0.1125

    # The rectangular block: centered at origin, spans:
    #   X: -rect_length/2 to +rect_length/2
    #   Y: -rect_width/2  to +rect_width/2
    #   Z: 0 to rect_height  (we'll center it at Z=rect_height/2)
    rect_block = (
        cq.Workplane("XY")
        .box(rect_length, rect_width, rect_height)
    )
    # rect_block is centered at (0, 0, 0), so it spans Z: -rect_height/2 to +rect_height/2

    # Build the trapezoidal prism using a 2D profile on the XZ plane, extruded in Y.
    # The trapezoid profile (in XZ plane):
    #   Long base (bottom) at Z = +rect_height/2  (top face of rectangle)
    #   Short base (top)   at Z = +rect_height/2 + trap_height
    #   Long base centered: X from -trap_long_base/2 to +trap_long_base/2
    #   Short base centered: X from -trap_short_base/2 to +trap_short_base/2

    z_bottom = rect_height / 2          # where trapezoid attaches to rectangle top
    z_top    = z_bottom + trap_height   # top of trapezoid

    # Trapezoid vertices in XZ plane (will be extruded in Y)
    # Bottom-left, Bottom-right, Top-right, Top-left
    x_bl = -trap_long_base  / 2
    x_br = +trap_long_base  / 2
    x_tl = -trap_short_base / 2
    x_tr = +trap_short_base / 2

    # Create the trapezoidal prism by building a face on the XZ plane and extruding in Y
    # We use the YZ workplane approach: define profile in XZ, extrude along Y

    trap_pts = [
        (x_bl, z_bottom),
        (x_br, z_bottom),
        (x_tr, z_top),
        (x_tl, z_top),
        (x_bl, z_bottom),  # close the polygon
    ]

    trap_prism = (
        cq.Workplane("XZ")
        .moveTo(trap_pts[0][0], trap_pts[0][1])
        .lineTo(trap_pts[1][0], trap_pts[1][1])
        .lineTo(trap_pts[2][0], trap_pts[2][1])
        .lineTo(trap_pts[3][0], trap_pts[3][1])
        .close()
        .extrude(rect_width)
    )

    # The extrusion goes in +Y from Y=0 to Y=rect_width.
    # We need to center it in Y: translate by -rect_width/2
    trap_prism = trap_prism.translate((0, -rect_width / 2, 0))

    # Combine the rectangle block and the trapezoidal prism
    result = rect_block.union(trap_prism)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00681760/gpt_generated.stl")