
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    # Main (taller) right trapezoid
    h1 = 40.0          # trapezoid height (Y direction)
    b1 = 60.0          # bottom base length (X direction)
    t1 = 30.0          # top base length (X direction)
    extrude1 = 25.0    # main extrusion (Z)

    # Secondary (shallower) right trapezoid, slightly larger in 2D
    margin = 3.0
    h2 = h1 + 2 * margin
    b2 = b1 + 2 * margin
    t2 = t1 + 2 * margin
    extrude2 = 6.0     # substantially less extruded than the first

    # Attach to the +X side of the first solid
    gap = 0.0
    x_attach = (b1 / 2.0) + (b2 / 2.0) + gap

    # --- Helper: build a right trapezoid wire on the current workplane ---
    # Right trapezoid: left side vertical, bottom horizontal, right side slanted, top horizontal.
    # Centered about origin in Y, with bottom at y=-h/2 and top at y=+h/2.
    def right_trapezoid(wp: cq.Workplane, bottom_len: float, top_len: float, height: float) -> cq.Workplane:
        yb = -height / 2.0
        yt =  height / 2.0
        xL = -bottom_len / 2.0
        xR =  bottom_len / 2.0
        xT = xL + top_len  # top edge starts at same left x, making it a "right" trapezoid

        return (
            wp
            .moveTo(xL, yb)
            .lineTo(xR, yb)     # bottom
            .lineTo(xT, yt)     # slanted right side
            .lineTo(xL, yt)     # top
            .close()
        )

    # --- Main solid ---
    main = (
        cq.Workplane("XY")
        .polyline([])  # no-op; keeps chain style consistent
    )
    main = right_trapezoid(cq.Workplane("XY"), b1, t1, h1).extrude(extrude1)

    # --- Secondary solid (slightly larger, much thinner), attached to +X side ---
    secondary = (
        right_trapezoid(cq.Workplane("XY").center(x_attach, 0), b2, t2, h2)
        .extrude(extrude2)
    )

    final_result = main.union(secondary)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00523882/gpt_generated.stl")