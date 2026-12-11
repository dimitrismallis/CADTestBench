
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    outer_radius = 40.0
    inner_radius = 35.0
    cylinder_height = 80.0
    tiny_hole_radius = 3.0
    tiny_hole_inner_radius = 1.5
    bottom_thickness = 5.0

    # Create the large hollow cylinder (tube)
    hollow_cylinder = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(cylinder_height)
    )

    # Create the bottom disc to close the cylinder
    bottom_disc = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(bottom_thickness)
    )

    # Create the tiny hollow ring (annular boss) in the center of the bottom disc
    tiny_hollow_ring = (
        cq.Workplane("XY")
        .workplane(offset=bottom_thickness)
        .circle(tiny_hole_radius)
        .circle(tiny_hole_inner_radius)
        .extrude(bottom_thickness * 0.8)
    )

    # Combine all parts
    final_result = (
        hollow_cylinder
        .union(bottom_disc)
        .union(tiny_hollow_ring)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00522355/gpt_generated.stl")