
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given in prompt) ---
    rect_x = 0.5
    rect_y = 0.433013
    top_thk = 0.125

    # Corner cut size to turn rectangle into an octagon (4 right triangles removed)
    # Choose a reasonable small value relative to the rectangle size.
    corner_cut = 0.08

    # Hex legs
    hex_diam = 0.5                 # across vertices (CadQuery polygon uses circumscribed circle diameter)
    hex_sides = 6
    leg_len = 0.75

    # Place hexagons at opposite ends along X, centered in Y.
    # Put their centers near the ends of the octagonal top, but still on it.
    # Ensure the hex fits within the top width in Y: hex circumradius = hex_diam/2.
    hex_r = hex_diam / 2.0
    x_offset = (rect_x / 2.0) - hex_r  # centers at +/-x_offset

    # --- Build octagonal top from rectangle with corner triangle cuts ---
    top2d = (
        cq.Workplane("XY")
        .rect(rect_x, rect_y)
        # Cut 4 right triangles at the corners (implemented as small squares rotated 45°)
        # A square of side s rotated 45° has corner "bite" that forms a right isosceles triangle.
        .vertices()
        .rect(corner_cut, corner_cut, angle=45, mode="s")
    )

    top = top2d.extrude(top_thk)

    # --- Add two hexagonal columns protruding outward from the top surface ---
    # "Outwards" interpreted as along +Z from the top face.
    legs = (
        top.faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .pushPoints([(-x_offset, 0.0), (x_offset, 0.0)])
        .polygon(hex_sides, hex_diam)
        .extrude(leg_len)
    )

    final_result = legs
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00998698/gpt_generated.stl")