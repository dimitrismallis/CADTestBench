
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    base = 80.0                 # triangle base length
    height = 180.0              # > 2x base to match prompt
    wall = 8.0                  # wall thickness of the rack
    thickness = 18.0            # extrusion thickness (Z)
    fillet_r = 2.0              # soften edges a bit

    # Outer right triangle (right angle at origin)
    outer = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base, 0)
        .lineTo(0, height)
        .close()
    )

    # Inner right triangle offset inward to create a hollow frame
    # Use offset2D to keep a consistent wall thickness.
    inner = outer.offset2D(-wall, kind="intersection")

    # Create a face with a hole (outer minus inner), then extrude
    rack = (
        outer
        .add(inner)                 # stack both wires
        .combineWires()             # make a single face with an inner wire
        .extrude(thickness)
    )

    # Optional edge softening
    rack = rack.edges().fillet(fillet_r)

    final_result = rack
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00980412/gpt_generated.stl")