
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as provided) ---
    base_len = 0.037173
    height_len = 0.759401
    thickness = 0.015931

    # Hollow wall thickness for the triangular "rack" frame
    # (not specified; chosen to create a visible hollow frame while remaining valid)
    wall = min(base_len, height_len) * 0.12

    # --- Build a hollow right-angled triangular sketch on XY ---
    # Outer right triangle with right angle at origin:
    # (0,0) -> (base,0) -> (0,height) -> back to (0,0)
    outer = (
        cq.Workplane("XY")
        .moveTo(0, 0)
        .lineTo(base_len, 0)
        .lineTo(0, height_len)
        .close()
    )

    # Inner triangle offset inward to create a hollow frame
    # Use offset2D with "intersection" to keep sharp corners.
    inner = outer.offset2D(-wall, kind="intersection")

    # Create a face from outer wire and subtract inner wire, then extrude
    final_result = (
        outer
        .add(inner)                 # stack: [outerWire, innerWire]
        .toPending()                # treat as pending wires for face creation
        .extrude(thickness)         # makes a solid from the face with a hole
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00980412/gpt_generated.stl")