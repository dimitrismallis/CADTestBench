
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Dimensions (inches) ---
    inner_diameter   = 0.70248   # inner bore of the pipe
    flange_diameter  = 0.825     # outer diameter of the flange
    pipe_height      = 0.75      # total height of the pipe body
    flange_height    = 0.01125   # thickness of the thin flange

    inner_radius  = inner_diameter  / 2.0
    flange_radius = flange_diameter / 2.0

    # We need a wall thickness for the pipe body.
    # The flange OD is 0.825", so we use that as the pipe OD as well,
    # giving a wall thickness = (0.825 - 0.70248) / 2 ≈ 0.061"
    pipe_outer_radius = flange_radius  # pipe body shares the flange OD

    # --- Step 1: Create the main pipe body (annular cylinder) ---
    # Outer cylinder for the pipe body
    pipe_body = (
        cq.Workplane("XY")
        .circle(pipe_outer_radius)
        .extrude(pipe_height)
    )

    # Subtract the inner bore through the full pipe height
    pipe_body = (
        pipe_body
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutThruAll()
    )

    # --- Step 2: Create the thin flange ring at the base ---
    # The flange sits at Z=0 (base of the pipe).
    # It extends from the pipe outer wall outward to flange_radius.
    # Since pipe_outer_radius == flange_radius here, the flange is
    # represented as a thin disk at the base with the bore subtracted.
    # To make the flange visually distinct, we model it as a separate
    # thin annular disk below the pipe body (at Z = -flange_height).

    flange = (
        cq.Workplane("XY")
        .workplane(offset=-flange_height)
        .circle(flange_radius)
        .extrude(flange_height)
    )

    # Subtract the inner bore from the flange
    flange = (
        flange
        .faces(">Z")
        .workplane()
        .circle(inner_radius)
        .cutThruAll()
    )

    # --- Step 3: Union pipe body and flange ---
    final_result = pipe_body.union(flange)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00039012/gpt_generated.stl")