
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    pipe_inner_radius = 10.0      # Inner radius of the pipe
    pipe_outer_radius = 12.0      # Outer radius of the pipe (2mm wall thickness)
    pipe_height       = 80.0      # Height/length of the pipe

    flange_outer_radius = 20.0    # Outer radius of the thin flange
    flange_thickness    = 2.0     # Thickness of the flange

    # --- Step 1: Create the main pipe body ---
    # Extrude the annular (ring) cross-section for the pipe
    pipe = (
        cq.Workplane("XY")
        .circle(pipe_outer_radius)   # Outer circle of pipe
        .circle(pipe_inner_radius)   # Inner circle (creates a hole via subtraction)
        .extrude(pipe_height)        # Positive extrusion upward
    )

    # --- Step 2: Create the flange at the bottom (Z=0) ---
    # The flange is a thin annular disk extending beyond the pipe outer radius.
    # We use a positive extrude for the flange ring area (from pipe_outer_radius to flange_outer_radius)
    # and a negative (cut) extrude for the inner bore to keep it hollow.

    # Build the flange as a thin disk with the inner bore cut through
    flange = (
        cq.Workplane("XY")
        .circle(flange_outer_radius)  # Outer edge of flange
        .circle(pipe_inner_radius)    # Inner bore (hollow through)
        .extrude(flange_thickness)    # Thin positive extrusion
    )

    # --- Step 3: Union the pipe and flange ---
    # The flange sits at Z=0 and the pipe rises from Z=0 upward.
    # Both share the same base plane so they naturally align.
    result = pipe.union(flange)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00039012/gpt_generated.stl")