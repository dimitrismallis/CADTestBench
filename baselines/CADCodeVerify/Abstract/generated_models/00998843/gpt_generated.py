import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters
    base_length = 60
    base_width = 30
    base_height = 10

    mid_length = base_length
    mid_width = 16
    mid_height = 10

    top_length = base_length
    top_width = 8
    top_height = 10

    hole_diameter = 8

    # Create base rectangle and extrude
    base = (
        cq.Workplane("XY")
        .rect(base_length, base_width)
        .extrude(base_height)
    )

    # Create the middle rectangle, flush at one end (+Y) of the base
    mid = (
        cq.Workplane("XY")
        .center(0, (base_width/2)-(mid_width/2))
        .rect(mid_length, mid_width)
        .extrude(mid_height)
        .translate((0, (base_width/2)-(mid_width/2), base_height))
    )

    # Create the top rectangle, flush at the same end (+Y) of the mid block
    top = (
        cq.Workplane("XY")
        .center(0, (base_width/2)-(top_width/2))
        .rect(top_length, top_width)
        .extrude(top_height)
        .translate((0, (base_width/2)-(top_width/2), base_height + mid_height))
    )

    # Combine base, mid, and top
    model = base.union(mid).union(top)

    # Place hole at the center of the uppermost block (top)
    total_height = base_height + mid_height + top_height
    model = (
        model
        .faces(">Z")  # top face of the top block
        .workplane(centerOption="ProjectedOrigin")
        .center(0, (base_width/2)-(top_width/2) + (top_width/2) - (base_width/2))
        .hole(hole_diameter, depth=total_height)
    )

    return model

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00998843/gpt_generated.stl')