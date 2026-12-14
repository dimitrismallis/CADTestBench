
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    side = 16.0                 # square side (roughly LEGO 1x1 footprint)
    height = 9.6                # brick height
    length = 30.0               # elongated length ~ almost 2x side (2*16=32)
    wall = 1.2                  # wall thickness for hollowing
    top_thickness = 1.2         # keep a "top" (roof) thickness
    stud_h = height / 7.0       # about 1/7th of the square extrusion height
    stud_d = 9.6                # typical-ish stud diameter

    # --- Base: extrude a square into an elongated brick ---
    base = (
        cq.Workplane("XY")
        .rect(side, side)
        .extrude(height)
        .translate((0, 0, height / 2.0))  # put bottom on Z=0
    )

    elongated = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .rect(length, side)
        .extrude(height, combine=True)
    )

    # --- Hollow out from the bottom, keeping the top intact ---
    # Create an inner "cavity" box and cut it, leaving walls and a top thickness.
    inner = (
        cq.Workplane("XY")
        .box(length - 2 * wall, side - 2 * wall, height - top_thickness, centered=True)
        .translate((0, 0, (height - top_thickness) / 2.0))  # cavity starts at bottom (Z=0)
    )

    hollowed = elongated.cut(inner)

    # --- Stud on top: extrude a circle on the top face ---
    final_result = (
        hollowed
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .circle(stud_d / 2.0)
        .extrude(stud_h)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00520726/gpt_generated.stl")