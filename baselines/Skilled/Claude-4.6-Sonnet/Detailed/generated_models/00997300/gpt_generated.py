
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    cyl_height   = 0.375
    cyl_diameter = 1.5
    cyl_radius   = cyl_diameter / 2  # 0.75

    central_hole_diameter = 0.1875

    small_hole_diameter = 0.1125
    small_hole_offset   = 0.24375   # radial distance from center
    num_small_holes     = 3

    # --- Main cylinder ---
    result = cq.Workplane("XY").cylinder(cyl_height, cyl_radius)

    # --- Central hole (through all) ---
    result = (
        result
        .faces(">Z").workplane()
        .circle(central_hole_diameter / 2)
        .cutThruAll()
    )

    # --- Three small holes arranged in equilateral triangle ---
    # Compute the (x, y) positions for 3 holes at 120° apart
    small_hole_positions = [
        (
            small_hole_offset * math.cos(math.radians(90 + i * 120)),
            small_hole_offset * math.sin(math.radians(90 + i * 120))
        )
        for i in range(num_small_holes)
    ]

    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(small_hole_positions)
        .circle(small_hole_diameter / 2)
        .cutThruAll()
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00997300/gpt_generated.stl")