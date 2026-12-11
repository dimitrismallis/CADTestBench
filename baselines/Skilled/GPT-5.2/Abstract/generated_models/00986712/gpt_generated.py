
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 80.0   # X direction (long)
    width  = 30.0   # Y direction (short)
    thick  = 10.0   # Z extrusion

    corner_r = 6.0  # radius for the two rounded corners on the same long edge

    hole_d = 4.0
    hole_edge_offset_x = 10.0   # how far in from each end (in X) the holes are
    hole_edge_offset_y = 7.0    # how far in from the rounded edge (in Y) the holes are

    # Rounded corners will be on the +Y long edge (top edge in the sketch)
    y_top = width / 2.0

    # Hole centers near the two rounded corners (same side as rounded corners: +Y side)
    hole_pts = [
        (-length / 2.0 + hole_edge_offset_x, y_top - hole_edge_offset_y),
        ( length / 2.0 - hole_edge_offset_x, y_top - hole_edge_offset_y),
    ]

    # --- Build base from sketch, round two corners on the same long edge, then extrude ---
    base = (
        cq.Workplane("XY")
        .rect(length, width)
        .vertices(">Y")              # the two vertices on the +Y edge (same long edge)
        .fillet(corner_r)            # round those two corners in the 2D profile
        .extrude(thick)
    )

    # --- Add two evenly-spaced holes on the same side as the rounded corners (top face) ---
    result = (
        base
        .faces(">Z").workplane()
        .pushPoints(hole_pts)
        .hole(hole_d)
    )

    final_result = result
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00986712/gpt_generated.stl")