
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (units as given) ---
    od = 0.702675
    wall = 0.049281
    width = 0.75

    ro = od / 2.0
    ri = ro - wall
    if ri <= 0:
        raise ValueError("Wall thickness too large; inner radius must be positive.")

    # --- Base hollow cylinder (pipe) ---
    pipe = (
        cq.Workplane("XY")
        .circle(ro)
        .circle(ri)
        .extrude(width)
    )

    # --- Cutting box to remove a sector-like portion ---
    # Box dimensions: diameter in Y and Z, and same width in X (extrusion direction is +Z here,
    # so we build the pipe along +Z; the "width" is the extrusion height).
    # We'll place the box so it intersects the pipe and removes a chunk.
    cut_box = (
        cq.Workplane("XY")
        .box(od, od, width, centered=True)
        # Shift the box in +X so it cuts away a portion of the ring rather than bisecting it.
        # This offset controls how much of the pipe is removed.
        .translate((ro * 0.6, 0, width / 2.0))
    )

    final_result = pipe.cut(cut_box)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00995686/gpt_generated.stl")