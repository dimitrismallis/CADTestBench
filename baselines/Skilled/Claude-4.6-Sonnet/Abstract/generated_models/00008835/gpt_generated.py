
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    square_size = 50.0       # Side length of the square (mm)
    extrude_height = 200.0   # Extensive extrusion height (mm)
    taper_angle = 3.0        # Slight taper/draft angle (degrees) for visual interest
    fillet_radius = 4.0      # Edge fillet radius (mm)
    chamfer_length = 2.0     # Top edge chamfer (mm)

    # --- Create the square profile and extrude extensively ---
    result = (
        cq.Workplane("XY")
        # Draw a square centered at the origin
        .rect(square_size, square_size)
        # Extrude with a taper angle for a dramatic, extensive extrusion
        .extrude(extrude_height, taper=taper_angle)
    )

    # --- Fillet the vertical edges for a refined look ---
    result = (
        result
        .edges("|Z")          # Select all edges parallel to Z (vertical edges)
        .fillet(fillet_radius)
    )

    # --- Chamfer the top edges ---
    result = (
        result
        .faces(">Z")          # Select the top face
        .edges()              # Select all edges of the top face
        .chamfer(chamfer_length)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00008835/gpt_generated.stl")