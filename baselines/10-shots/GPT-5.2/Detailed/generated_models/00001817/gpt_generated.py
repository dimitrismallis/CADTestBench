
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    top_L = 1.20302
    top_W = 0.55872
    top_H = 0.020134

    leg_S = 0.060403  # square side length (X and Y)
    leg_H = 0.75

    # Table top centered on origin, extruded upward from Z=0
    top = (
        cq.Workplane("XY")
        .rect(top_L, top_W)
        .extrude(top_H)
    )

    # Leg placement: inset by half leg size from each edge of the tabletop
    x_off = top_L / 2.0 - leg_S / 2.0
    y_off = top_W / 2.0 - leg_S / 2.0

    leg_positions = [
        ( x_off,  y_off),
        ( x_off, -y_off),
        (-x_off,  y_off),
        (-x_off, -y_off),
    ]

    # Create four legs starting from the bottom face of the tabletop and extrude downward
    legs = (
        top.faces("<Z").workplane()
        .pushPoints(leg_positions)
        .rect(leg_S, leg_S)
        .extrude(-leg_H)
    )

    final_result = top.union(legs)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00001817/gpt_generated.stl")