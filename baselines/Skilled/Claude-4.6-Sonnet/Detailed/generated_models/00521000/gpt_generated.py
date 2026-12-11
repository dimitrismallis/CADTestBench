
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    height = 0.010714
    outer_diameter = 1.5
    wall_thickness = 0.171429  # = 0.342858 / 2
    inner_diameter = outer_diameter - 0.342858  # = 1.5 - 0.342858 = 1.157142

    outer_radius = outer_diameter / 2  # 0.75
    inner_radius = inner_diameter / 2  # 0.578571

    hole_diameter = 0.105429
    hole_radius = hole_diameter / 2

    # Radius at which hole centers are placed:
    # outer_radius - (outer_diameter - inner_diameter) / 4
    # = 0.75 - (0.342858) / 4
    # = 0.75 - 0.085714
    # = 0.664286
    hole_center_radius = outer_radius - (outer_diameter - inner_diameter) / 4

    # --- Create the ring (annulus) ---
    ring = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # --- Create three holes in triangular formation ---
    # Angles: 0°, 120°, 240°
    angles = [0, 120, 240]

    for angle_deg in angles:
        angle_rad = math.radians(angle_deg)
        hx = hole_center_radius * math.cos(angle_rad)
        hy = hole_center_radius * math.sin(angle_rad)

        hole_cutter = (
            cq.Workplane("XY")
            .moveTo(hx, hy)
            .circle(hole_radius)
            .extrude(height)
        )

        ring = ring.cut(hole_cutter)

    # --- Rotate -90 degrees around Z-axis ---
    ring = ring.rotate((0, 0, 0), (0, 0, 1), -90)

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00521000/gpt_generated.stl")