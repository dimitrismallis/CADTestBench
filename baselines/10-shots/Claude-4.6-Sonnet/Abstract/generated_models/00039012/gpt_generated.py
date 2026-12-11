
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Pipe dimensions
    pipe_inner_radius = 10.0   # Inner radius of the pipe
    pipe_outer_radius = 13.0   # Outer radius of the pipe wall
    pipe_height       = 80.0   # Total height of the pipe

    # Flange dimensions
    flange_outer_radius = 22.0  # Outer radius of the thin flange
    flange_thickness    = 3.0   # Thickness (height) of the flange

    # --- Step 1: Create the solid pipe body (outer cylinder) ---
    pipe_body = (
        cq.Workplane("XY")
        .circle(pipe_outer_radius)
        .extrude(pipe_height)
    )

    # --- Step 2: Hollow out the pipe with a negative extrusion (inner bore) ---
    pipe_hollow = (
        cq.Workplane("XY")
        .circle(pipe_inner_radius)
        .extrude(pipe_height)
    )

    hollow_pipe = pipe_body.cut(pipe_hollow)

    # --- Step 3: Create the thin flange at the base (bottom end, z=0) ---
    # The flange is a thin disc that extends beyond the pipe outer radius
    flange = (
        cq.Workplane("XY")
        .circle(flange_outer_radius)   # Outer edge of flange
        .extrude(flange_thickness)     # Very thin extrusion
    )

    # Cut the inner bore through the flange so it remains hollow
    flange_bore = (
        cq.Workplane("XY")
        .circle(pipe_inner_radius)
        .extrude(flange_thickness)
    )

    flange_ring = flange.cut(flange_bore)

    # --- Step 4: Union the hollow pipe and the flange ---
    result = hollow_pipe.union(flange_ring)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00039012/gpt_generated.stl")