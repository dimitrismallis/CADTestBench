
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 40
    inner_radius = 35
    height = 80
    bottom_thickness = 5
    hole_outer_radius = 5
    hole_inner_radius = 2

    # Create the hollow cylinder (tube)
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create the bottom cap (solid circle closing the bottom)
    bottom_cap = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(bottom_thickness)
    )

    # Create a tiny hollow circle (small tube/hole) in the middle of the bottom cap
    tiny_hollow = (
        cq.Workplane("XY")
        .circle(hole_outer_radius)
        .circle(hole_inner_radius)
        .extrude(bottom_thickness)
    )

    # Combine all parts
    result = hollow_cylinder.union(bottom_cap).union(tiny_hollow)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00522355/gpt_generated.stl")