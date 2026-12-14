
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    length = 1.08869
    width = 0.870954
    thickness = 0.108869

    top_fillet_r = 0.217746

    hole_d = 0.195965
    hole_r = hole_d / 2.0
    hole_offset_from_left = 0.228625  # from left edge to hole center
    hole_top_margin = 0.0            # "just below the top edges" -> tangent to top edge

    # Rectangle is centered at origin by default:
    # left edge x = -length/2, top edge y = +width/2
    hole_x = -length / 2.0 + hole_offset_from_left
    hole_y = width / 2.0 - hole_r - hole_top_margin

    # --- Build tag body with rounded top corners only ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .extrude(thickness)
    )

    # Fillet only the two top corners (vertical edges at y = +width/2)
    base = (
        base
        .edges("|Z and >Y")
        .fillet(top_fillet_r)
    )

    # --- Hole cut on top face ---
    final_result = (
        base
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .center(hole_x, hole_y)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00670266/gpt_generated.stl")