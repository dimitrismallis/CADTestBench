
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters for Trapezoid 1 ---
    base1   = 1.11043
    top1    = 0.55953
    height1 = 0.625913
    width1  = 1.0011   # extrusion depth along Y

    # --- Parameters for Trapezoid 2 ---
    base2   = 1.27908
    top2    = 0.619642
    height2 = 0.75
    width2  = 0.201835  # extrusion depth along Y

    # -------------------------------------------------------
    # Helper: build a right-trapezoid profile in the XZ plane
    # The right angle is at the bottom-left corner.
    #   bottom-left  = (0, 0)
    #   bottom-right = (base, 0)
    #   top-left     = (0, height)          ← right angle here
    #   top-right    = (top_len, height)
    # -------------------------------------------------------
    def make_trap_wire(base, top_len, height):
        pts = [
            (0,        0),
            (base,     0),
            (top_len,  height),
            (0,        height),
        ]
        wire = (
            cq.Workplane("XZ")
            .moveTo(pts[0][0], pts[0][1])
            .lineTo(pts[1][0], pts[1][1])
            .lineTo(pts[2][0], pts[2][1])
            .lineTo(pts[3][0], pts[3][1])
            .close()
        )
        return wire

    # -------------------------------------------------------
    # Build Trapezoid Prism 1
    # Profile in XZ plane, extruded along +Y for width1
    # -------------------------------------------------------
    trap1 = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(base1, 0)
        .lineTo(top1, height1)
        .lineTo(0, height1)
        .close()
        .extrude(width1)
    )

    # -------------------------------------------------------
    # Build Trapezoid Prism 2
    # Profile in XZ plane, extruded along +Y for width2
    # -------------------------------------------------------
    trap2 = (
        cq.Workplane("XZ")
        .moveTo(0, 0)
        .lineTo(base2, 0)
        .lineTo(top2, height2)
        .lineTo(0, height2)
        .close()
        .extrude(width2)
    )

    # -------------------------------------------------------
    # Align Trap2 to the side of Trap1
    #
    # Strategy:
    #   - Trap1 occupies X:[0, base1], Y:[0, width1], Z:[0, height1]
    #   - We attach Trap2 to the +Y face of Trap1 (at Y = width1)
    #   - Center Trap2 in X relative to Trap1
    #   - Align Trap2 bottom (Z=0) with Trap1 bottom (Z=0)
    #
    # Trap2 profile is slightly larger (wider base, taller),
    # but much less extruded (width2 << width1).
    #
    # We rotate Trap2 180° about Z so its slanted face faces
    # outward (away from Trap1), giving a mirrored attachment.
    # Then translate so it sits flush against the +Y face of Trap1.
    # -------------------------------------------------------

    # Center offset in X: align centers of base1 and base2
    x_offset = (base1 - base2) / 2.0

    # After 180° rotation about Z (at its own origin):
    #   original point (x, y, z) → (-x, -y, z)
    # The base2 extent in X goes from -base2 to 0, so shift

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00523882/gpt_generated.stl")