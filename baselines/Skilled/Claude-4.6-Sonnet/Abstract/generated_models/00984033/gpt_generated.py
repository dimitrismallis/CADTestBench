
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    plate_length = 120.0   # long dimension (X)
    plate_width  = 60.0    # wide dimension (Y)
    plate_thickness = 5.0  # Z height

    hole_radius   = 4.0    # small relative to plate
    hole_spacing  = 12.0   # center-to-center spacing along X
    hole_margin_x = 15.0   # distance from left edge to first hole center
    hole_margin_y = 12.0   # distance from top edge to hole centers

    # Plate is centered at origin, so:
    #   left edge  X = -plate_length / 2
    #   top  edge  Y = +plate_width  / 2
    left_edge = -plate_length / 2.0
    top_edge  =  plate_width  / 2.0

    # Compute hole centers (near top-left corner)
    hole_y = top_edge - hole_margin_y          # slightly below top edge

    hole_centers = [
        (left_edge + hole_margin_x + i * hole_spacing, hole_y)
        for i in range(3)
    ]

    # --- Build the model ---
    result = (
        cq.Workplane("XY")
        # Create the rectangular plate
        .rect(plate_length, plate_width)
        .extrude(plate_thickness)
        # Select the top face and create a workplane for cutting
        .faces(">Z")
        .workplane()
        # Push the three hole center points onto the stack
        .pushPoints(hole_centers)
        # Cut circular holes through the plate
        .circle(hole_radius)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00984033/gpt_generated.stl")