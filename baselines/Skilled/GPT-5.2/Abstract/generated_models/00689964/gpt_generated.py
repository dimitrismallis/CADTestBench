
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    head_flat_to_flat = 12.0   # hex head size across flats
    head_height = 5.0          # hex head thickness
    shank_diameter = 6.0       # bolt/screw shank diameter
    shank_length = 25.0        # shank length protruding from head

    # Convert across-flats to circumscribed circle diameter for polygon()
    # For a regular hexagon: across_flats = 2 * R * cos(30°) = R * sqrt(3)
    # where R is circumradius. polygon() takes diameter = 2*R.
    hex_circum_diam = 2.0 * (head_flat_to_flat / math.sqrt(3.0))

    # --- Build hex head ---
    head = (
        cq.Workplane("XY")
        .polygon(6, hex_circum_diam)   # regular hexagon centered at origin
        .extrude(head_height)
    )

    # --- Build cylindrical shank from the top face of the head ---
    screw = (
        head
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(shank_diameter / 2.0)
        .extrude(shank_length)
    )

    final_result = screw
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00689964/gpt_generated.stl")