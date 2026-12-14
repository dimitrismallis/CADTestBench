
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    ring_outer_radius = 15.0   # outer radius of the ring
    ring_inner_radius = 12.0   # inner radius (ring width = 3.0 mm)
    ring_height       = 2.0    # thickness/height of the ring

    hole_diameter     = 1.5    # diameter of small holes (< ring width of 3mm)
    hole_radius_pos   = 13.5   # radial position of hole centers (midpoint of ring width)

    # --- Build the ring ---
    ring = (
        cq.Workplane("XY")
        .circle(ring_outer_radius)
        .circle(ring_inner_radius)
        .extrude(ring_height)
    )

    # --- Position three holes in a triangular formation ---
    # Angles: 90°, 210°, 330° → equilateral triangle
    angles_deg = [90, 210, 330]

    for angle_deg in angles_deg:
        angle_rad = math.radians(angle_deg)
        hx = hole_radius_pos * math.cos(angle_rad)
        hy = hole_radius_pos * math.sin(angle_rad)

        ring = (
            ring
            .faces(">Z")
            .workplane()
            .center(hx, hy)
            .circle(hole_diameter / 2.0)
            .cutThruAll()
        )

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00521000/gpt_generated.stl")