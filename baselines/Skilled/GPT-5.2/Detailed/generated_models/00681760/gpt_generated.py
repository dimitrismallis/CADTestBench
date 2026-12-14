
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    L = 0.525    # rectangle length (X)
    W = 0.75     # extrusion width (Y)
    H = 0.1125   # rectangle height (Z) and trapezium height (Z in sketch)

    trap_long = L
    trap_short = 0.3
    trap_h = H  # trapezium height in the sketch plane

    # We will build the 2D profile in the XZ plane and then extrude along Y by W.
    # Rectangle spans: x in [-L/2, +L/2], z in [0, H]
    # Trapezium is attached to the rectangle's +X long edge at x=+L/2,
    # with its *shorter* base coincident with that edge (vertical segment from z=0..H).
    #
    # Trapezium geometry in XZ:
    # - short base length = trap_h, located at x = +L/2 (vertical segment)
    # - long base length  = trap_h, located at x = +L/2 + dx (vertical segment)
    # where dx is chosen so that the slanted sides produce the requested base lengths
    # along the "base direction" (here, along X). In this construction, the "bases"
    # are horizontal segments at z=0 and z=H:
    #   bottom base length = trap_long
    #   top base length    = trap_short
    #
    # To satisfy that, we center the trapezium in X about its midline and then translate
    # so that the top (short) base's left endpoint lies on x=+L/2.
    #
    # Define trapezium points (before translation) with bottom base on z=0, top base on z=trap_h:
    # bottom: from x=-trap_long/2 to +trap_long/2
    # top:    from x=-trap_short/2 to +trap_short/2
    # Then translate in X so that top-left point is at x=+L/2.
    x_tl = -trap_short / 2.0
    x_shift = (L / 2.0) - x_tl  # makes top-left land on rectangle +X edge

    # Trapezium points after translation
    p1 = ( (-trap_long/2.0) + x_shift, 0.0 )        # bottom-left
    p2 = ( ( trap_long/2.0) + x_shift, 0.0 )        # bottom-right
    p3 = ( ( trap_short/2.0) + x_shift, trap_h )    # top-right
    p4 = ( (-trap_short/2.0) + x_shift, trap_h )    # top-left (this is at x=+L/2)

    # Build combined 2D profile on XZ plane:
    # - base rectangle
    # - add trapezium (fused) attached at +X edge
    profile = (
        cq.Workplane("XZ")
        .rect(L, H, centered=True)          # centered in X, centered in Z about origin
        .translate((0, H/2.0, 0))           # move so rectangle sits on z=0..H (since XZ plane uses (x,z))
        .polyline([p1, p2, p3, p4]).close() # trapezium
    )

    # Extrude along Y by W, centered about Y=0
    final_result = profile.extrude(W, centered=True)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00681760/gpt_generated.stl")