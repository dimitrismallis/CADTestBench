
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    # Large cylinder
    large_height = 0.75
    large_diameter = 0.470339
    large_radius = large_diameter / 2

    # Small cylinder (second)
    small_height = 0.082627       # 1/8th of large height
    small_diameter = 0.152542     # 1/4th of large diameter
    small_radius = small_diameter / 2

    # Third cylinder (concentric with second)
    third_height = 0.190678       # twice the height of second
    third_diameter = 0.075981     # half the diameter of second
    third_radius = third_diameter / 2

    # Padding from edge of large cylinder
    padding = 0.247881

    # Offset from center: place second/third cylinders "slightly below center"
    # The offset is: large_radius - padding - small_radius
    offset = large_radius - padding - small_radius

    # --- Build the large cylinder centered at origin along Z ---
    large_cyl = (
        cq.Workplane("XY")
        .cylinder(large_height, large_radius)
    )

    # --- Second cylinder: protrudes from the bottom face of the large cylinder ---
    # Bottom face of large cylinder is at z = -large_height/2
    # The second cylinder protrudes downward (in -Z direction)
    # Center of second cylinder is at z = -large_height/2 - small_height/2
    # Offset in Y direction (slightly below center means offset in -Y)
    second_cyl_z = -large_height / 2 - small_height / 2
    second_cyl = (
        cq.Workplane("XY")
        .workplane(offset=second_cyl_z)
        .center(0, -offset)
        .cylinder(small_height, small_radius)
    )

    # --- Third cylinder: concentric with second, protrudes further outward ---
    # Protrudes further in -Z from the bottom of the second cylinder
    third_cyl_z = -large_height / 2 - small_height - third_height / 2
    third_cyl = (
        cq.Workplane("XY")
        .workplane(offset=third_cyl_z)
        .center(0, -offset)
        .cylinder(third_height, third_radius)
    )

    # --- Combine all three cylinders ---
    assembly = large_cyl.union(second_cyl).union(third_cyl)

    # --- Rotate entire assembly by -90 degrees around Y-axis ---
    final_result = assembly.rotate((0, 0, 0), (0, 1, 0), -90)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00670268/gpt_generated.stl")