
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    block_L = 80.0   # X length
    block_W = 40.0   # Y width (shorter edge direction)
    block_H = 20.0   # Z height

    hole_d = 20.0
    hole_r = hole_d / 2.0

    # Place the circle "above the midpoint" of the rectangle in +Y direction
    hole_offset_y = 8.0  # distance from rectangle midpoint toward +Y

    # Slit parameters (wire-cutter-like: narrow slot with rounded ends)
    slit_width = 2.0
    # Start at top of circular hole (in XY): y = hole_center_y + hole_r
    # End at the +Y short edge of the rectangle: y = +block_W/2
    slit_start_y = hole_offset_y + hole_r
    slit_end_y = block_W / 2.0
    slit_len = max(0.1, slit_end_y - slit_start_y)  # ensure positive

    # --- Base block ---
    base = cq.Workplane("XY").rect(block_L, block_W).extrude(block_H)

    # --- Circular hole (cut through the block) ---
    # "Negatively extrude" implemented as a cut from the top face through all.
    with_hole = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0, hole_offset_y)
        .circle(hole_r)
        .cutThruAll()
    )

    # --- Thin slit from top of circular hole to the shorter edge (through all) ---
    # Use a slot with semicircular ends to mimic a wire-cutter path.
    slit_center_y = (slit_start_y + slit_end_y) / 2.0
    with_slit = (
        with_hole
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .center(0, slit_center_y)
        .slot2D(slit_len, slit_width, angle=90)  # angle=90 => slot length along Y
        .cutThruAll()
    )

    final_result = with_slit
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00034100/gpt_generated.stl")