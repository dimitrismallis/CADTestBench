
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    total_height = 0.56371

    # First half (smaller hole)
    height1 = 0.242143
    inner_radius1 = 0.332143 / 2.0  # hole radius for first section

    # Second half (larger hole)
    height2 = 0.321568
    inner_radius2 = 0.728571 / 2.0  # hole radius for second section

    # Outer radius — must be larger than both inner radii
    # Use the larger inner radius plus a wall thickness
    wall_thickness = 0.1
    outer_radius = inner_radius2 + wall_thickness

    # --- First section: smaller hole ---
    # Cross-section is an annulus (outer circle minus inner circle)
    part = (
        cq.Workplane("XY")
        .circle(outer_radius)          # outer profile
        .circle(inner_radius1)         # inner hole (smaller)
        .extrude(height1)              # extrude first section
    )

    # --- Second section: larger hole ---
    # Build on top of the first section
    part = (
        part
        .faces(">Z")                   # select top face of first section
        .workplane()                   # set workplane there
        .circle(outer_radius)          # outer profile (same outer diameter)
        .circle(inner_radius2)         # inner hole (larger)
        .extrude(height2)              # extrude second section
    )

    return part

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00039681/gpt_generated.stl")