
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Main plate dimensions
    plate_length = 0.03547   # X dimension
    plate_width  = 1.27689   # Y dimension
    plate_height = 0.14188   # Z dimension (extrusion height)

    # Hole dimensions
    hole_length = 0.03547    # X dimension (same as plate)
    hole_width  = 0.5677508  # Y dimension
    hole_height = 0.094585   # Z dimension (depth of cut)

    # Padding between holes and edges
    padding = 0.047292

    # --- Create the base plate ---
    # Centered at origin by default
    plate = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)
        .extrude(plate_height)
    )

    # --- Compute hole positions ---
    # The plate spans from -plate_width/2 to +plate_width/2 in Y
    # Two holes, each of hole_width, separated by padding in the center
    # and padded from the outer edges
    #
    # Layout (Y axis):
    #   [padding][hole_width][padding][hole_width][padding]
    # Total used: 2*hole_width + 3*padding
    # Check: 2*0.5677508 + 3*0.047292 = 1.1355016 + 0.141876 = 1.2773776 ≈ 1.27689 ✓
    #
    # Hole 1 center Y: -plate_width/2 + padding + hole_width/2
    # Hole 2 center Y: +plate_width/2 - padding - hole_width/2

    hole1_center_y = -plate_width / 2.0 + padding + hole_width / 2.0
    hole2_center_y =  plate_width / 2.0 - padding - hole_width / 2.0

    # Holes are cut from the top face downward by hole_height
    # Top face is at Z = plate_height (since box is centered, top is at plate_height/2)
    # We work on the top face workplane

    # --- Cut hole 1 ---
    plate = (
        plate
        .faces(">Z").workplane()
        .center(0, hole1_center_y)
        .rect(hole_length, hole_width)
        .cutBlind(hole_height)
    )

    # --- Cut hole 2 ---
    plate = (
        plate
        .faces(">Z").workplane()
        .center(0, hole2_center_y)
        .rect(hole_length, hole_width)
        .cutBlind(hole_height)
    )

    # --- Translate the final part ---
    # Center in Z based on height: the plate is already centered in Z (from extrude centered)
    # Actually, extrude goes from Z=0 to Z=plate_height by default (not centered)
    # So current Z center is at plate_height/2
    # We need to translate so it's centered in Z → shift by -plate_height/2
    # And offset in Y by 0.111555
    y_offset = 0.111555
    z_offset = -plate_height / 2.0  # center in Z

    final_result = plate.translate((0, y_offset, z_offset))

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521437/gpt_generated.stl")