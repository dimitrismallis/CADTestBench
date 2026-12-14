
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    pipe_length = 30.0        # length of each pipe half
    
    # Smaller hole half
    small_inner_r = 8.0       # inner radius of smaller hole section
    small_outer_r = 12.0      # outer radius of smaller hole section
    
    # Larger hole half — inner diameter ~3/2 of small inner diameter (so small is ~2/3 of large)
    large_inner_r = 12.0      # inner radius of larger hole section (= 3/2 * 8)
    large_outer_r = 16.0      # outer radius of larger hole section

    # --- First half: smaller hole cross-section extruded along +Z ---
    # Annular cross-section: outer circle minus inner circle
    first_half = (
        cq.Workplane("XY")
        .circle(small_outer_r)   # outer profile
        .circle(small_inner_r)   # inner hole (creates annulus)
        .extrude(pipe_length)
    )

    # --- Second half: larger hole cross-section extruded from the top face of first half ---
    result = (
        first_half
        .faces(">Z")             # select the top face of the first half
        .workplane()             # set workplane there
        .circle(large_outer_r)   # outer profile of second half
        .circle(large_inner_r)   # inner hole of second half
        .extrude(pipe_length)    # extrude upward
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00039681/gpt_generated.stl")