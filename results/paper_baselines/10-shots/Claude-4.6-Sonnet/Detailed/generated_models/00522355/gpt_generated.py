
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    outer_radius = 0.533654 / 2
    wall_thickness = 0.017308
    inner_radius = outer_radius - wall_thickness
    height = 0.75

    # Create the hollow cylinder (tube)
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
    )

    # Create the bottom disc to close off the cylinder
    bottom_disc = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(wall_thickness)
    )

    # Combine hollow cylinder with bottom disc
    result = hollow_cylinder.union(bottom_disc)

    # Create the tiny hollow circle (recess) in the middle of the bottom
    tiny_outer_diameter = 0.090144
    tiny_outer_radius = tiny_outer_diameter / 2
    tiny_depth = 0.034616
    tiny_inner_radius = tiny_outer_radius - wall_thickness

    # Add a small hollow cylinder (boss with hole) at the bottom center
    tiny_hollow = (
        cq.Workplane("XY")
        .circle(tiny_outer_radius)
        .circle(tiny_inner_radius)
        .extrude(tiny_depth)
    )

    result = result.union(tiny_hollow)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00522355/gpt_generated.stl")