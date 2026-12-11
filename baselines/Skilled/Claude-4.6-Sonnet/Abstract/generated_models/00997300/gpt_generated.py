
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cylinder_radius = 50.0       # Large cylinder radius (diameter = 100mm)
    cylinder_height = 20.0       # Short height

    center_hole_diameter = cylinder_radius * 2 / 8   # 1/8th of cylinder diameter = 12.5mm

    small_hole_diameter = center_hole_diameter / 2   # Even smaller holes = 6.25mm

    # Triangular formation radius (distance from center to small holes)
    triangle_radius = cylinder_radius * 0.35         # ~35% of cylinder radius

    # --- Build the model ---
    # Start with the large short cylinder
    result = (
        cq.Workplane("XY")
        .cylinder(cylinder_height, cylinder_radius)
    )

    # Cut the center hole (1/8th diameter of cylinder) through all
    result = (
        result
        .faces(">Z")
        .workplane()
        .hole(center_hole_diameter)
    )

    # Calculate the three positions for the small holes in a triangular formation
    # Evenly spaced at 120 degrees apart
    small_hole_positions = []
    for i in range(3):
        angle_deg = 90 + i * 120   # Start at 90° so triangle points upward
        angle_rad = math.radians(angle_deg)
        x = triangle_radius * math.cos(angle_rad)
        y = triangle_radius * math.sin(angle_rad)
        small_hole_positions.append((x, y))

    # Cut the three small holes in triangular formation
    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints(small_hole_positions)
        .hole(small_hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00997300/gpt_generated.stl")