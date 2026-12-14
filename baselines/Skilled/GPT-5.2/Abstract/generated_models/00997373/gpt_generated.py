
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    length = 80.0   # X
    width  = 30.0   # Y (smaller side)
    thick  = 6.0    # Z (small extrusion)

    hole_d = 4.0
    # Place holes aligned along the smaller side (Y direction),
    # and shifted toward one side of the object (toward +X).
    x_offset = length * 0.25
    y_positions = [-8.0, 0.0, 8.0]

    # --- Base solid: sketch rectangle then extrude ---
    base = cq.Workplane("XY").rect(length, width).extrude(thick)

    # --- Three holes on the top face ---
    holes = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints([(x_offset, y, 0) for y in y_positions])
        .hole(hole_d)
    )

    final_result = holes
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997373/gpt_generated.stl")