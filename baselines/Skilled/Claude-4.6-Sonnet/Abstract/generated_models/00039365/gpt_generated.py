
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Parallelogram parameters
    base_width   = 60.0   # length of the bottom/top edge
    height       = 40.0   # vertical height of the parallelogram
    shear_offset = 20.0   # horizontal offset (shear) for the slanted sides
    depth        = 15.0   # extrusion depth

    # Square hole parameters
    sq_side      = 18.0   # side length of the square hole

    # --- Step 1: Sketch the parallelogram on the XY plane ---
    # Vertices (counter-clockwise):
    #   bottom-left  : (0, 0)
    #   bottom-right : (base_width, 0)
    #   top-right    : (base_width + shear_offset, height)
    #   top-left     : (shear_offset, height)
    parallelogram = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base_width, 0)
        .lineTo(base_width + shear_offset, height)
        .lineTo(shear_offset, height)
        .close()
        .extrude(depth)
    )

    # --- Step 2: Compute the centroid of the parallelogram face ---
    # Centroid of the four vertices:
    cx = (0 + base_width + base_width + shear_offset + shear_offset) / 4.0
    cy = (0 + 0 + height + height) / 4.0
    # cx = (2*base_width + 2*shear_offset) / 4 = (base_width + shear_offset) / 2
    cx = (base_width + shear_offset) / 2.0
    cy = height / 2.0

    # --- Step 3: Draw a square centred at the parallelogram centroid
    #             on the top face, then cut (negative extrude) through all ---
    half = sq_side / 2.0

    final_result = (
        parallelogram
        .faces(">Z")          # select the top face
        .workplane()          # establish workplane on top face
        .center(cx, cy)       # move origin to centroid of parallelogram
        .rect(sq_side, sq_side)
        .cutThruAll()         # remove material all the way through
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00039365/gpt_generated.stl")