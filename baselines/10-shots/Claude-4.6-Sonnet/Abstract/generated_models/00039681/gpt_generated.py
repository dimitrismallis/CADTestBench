
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define dimensions
    outer_diameter = 40.0       # Outer diameter of the pipe
    outer_radius = outer_diameter / 2.0

    # Smaller hole (first half)
    small_inner_diameter = 20.0  # ~2/3 of large inner diameter
    small_inner_radius = small_inner_diameter / 2.0

    # Larger hole (second half)
    large_inner_diameter = 30.0  # Full inner diameter
    large_inner_radius = large_inner_diameter / 2.0

    # Height of each half
    half_length = 30.0

    # First half: pipe with smaller hole
    first_half = (
        cq.Workplane("XY")
        .circle(outer_radius)   # Outer wall
        .circle(small_inner_radius)  # Inner hole (smaller)
        .extrude(half_length)
    )

    # Second half: pipe with larger hole
    # Start from the top face of the first half
    second_half = (
        cq.Workplane("XY")
        .workplane(offset=half_length)
        .circle(outer_radius)        # Outer wall (same)
        .circle(large_inner_radius)  # Inner hole (larger)
        .extrude(half_length)
    )

    # Combine both halves
    result = first_half.union(second_half)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00039681/gpt_generated.stl")