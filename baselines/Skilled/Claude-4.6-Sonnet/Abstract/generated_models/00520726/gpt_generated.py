
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    side = 8.0          # side length of the square base (standard Lego stud spacing)
    height = 9.6        # height of the brick body (almost twice the side... adjusted for Lego proportions)
    wall_thickness = 1.2  # wall thickness for hollowing
    stud_radius = 2.4   # radius of the stud on top
    stud_height = height / 7.0  # stud height is ~1/7th of the brick height

    # --- Step 1: Extrude the square base ---
    brick = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
    )

    # --- Step 2: Hollow out the brick (keep the top, open the bottom) ---
    # Shell with negative thickness opens the bottom face (min Z face)
    brick = (
        brick
        .faces("<Z")
        .shell(-wall_thickness)
    )

    # --- Step 3: Add a stud on top ---
    brick = (
        brick
        .faces(">Z")
        .workplane()
        .circle(stud_radius)
        .extrude(stud_height)
    )

    return brick

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00520726/gpt_generated.stl")