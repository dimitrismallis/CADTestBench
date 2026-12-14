
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    ring_outer_d = 30.0
    ring_width = 2.0                 # small radial thickness
    ring_height = 3.0                # ring thickness in Z

    ring_outer_r = ring_outer_d / 2.0
    ring_inner_r = ring_outer_r - ring_width

    hole_d = 1.2                     # smaller than ring_width (2.0)
    hole_r = hole_d / 2.0

    # Place the 3 holes on the ring's mid-radius, 120° apart (triangular formation)
    hole_pitch_r = (ring_outer_r + ring_inner_r) / 2.0

    # --- Build ring (washer) ---
    ring = (
        cq.Workplane("XY")
        .circle(ring_outer_r)
        .circle(ring_inner_r)
        .extrude(ring_height)
    )

    # --- Cut three small holes through the ring ---
    angles_deg = [0.0, 120.0, 240.0]
    pts = [
        (hole_pitch_r * math.cos(math.radians(a)),
         hole_pitch_r * math.sin(math.radians(a)))
        for a in angles_deg
    ]

    final_result = (
        ring
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .pushPoints(pts)
        .hole(hole_d)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00521000/gpt_generated.stl")