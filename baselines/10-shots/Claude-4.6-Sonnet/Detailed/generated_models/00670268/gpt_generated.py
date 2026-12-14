
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    large_cyl_height = 0.75
    large_cyl_diameter = 0.470339
    large_cyl_radius = large_cyl_diameter / 2

    small_cyl_height = 0.082627       # 1/8th of large height
    small_cyl_diameter = 0.152542     # 1/4th of large diameter
    small_cyl_radius = small_cyl_diameter / 2

    third_cyl_height = 0.190678       # twice the height of second cylinder
    third_cyl_diameter = 0.075981     # half the diameter of second cylinder
    third_cyl_radius = third_cyl_diameter / 2

    padding = 0.247881  # distance from edge of large cylinder

    # The offset from center for the small cylinders:
    # "positioned slightly below the center" using padding from edge
    # offset = large_cyl_radius - padding
    offset_y = -(large_cyl_radius - padding)

    # Create the large cylinder centered at origin
    large_cyl = (
        cq.Workplane("XY")
        .cylinder(large_cyl_height, large_cyl_radius)
    )

    # The large cylinder spans from z = -large_cyl_height/2 to z = large_cyl_height/2
    # One circular base is at z = -large_cyl_height/2 (bottom face)
    # We'll place the small cylinders protruding from the bottom face (z = -large_cyl_height/2)
    # The small cylinder protrudes downward (in -Z direction)

    base_z = -large_cyl_height / 2

    # Create second cylinder protruding from the bottom base
    # It protrudes downward, so it goes from base_z to base_z - small_cyl_height
    small_cyl = (
        cq.Workplane("XY")
        .workplane(offset=base_z)
        .center(0, offset_y)
        .circle(small_cyl_radius)
        .extrude(-small_cyl_height)
    )

    # Create third cylinder concentric with second, protruding further outward
    # It protrudes from the end of the second cylinder downward
    third_cyl_base_z = base_z - small_cyl_height
    third_cyl = (
        cq.Workplane("XY")
        .workplane(offset=third_cyl_base_z)
        .center(0, offset_y)
        .circle(third_cyl_radius)
        .extrude(-third_cyl_height)
    )

    # Combine all three cylinders
    assembly = large_cyl.union(small_cyl).union(third_cyl)

    # Rotate the entire assembly by -90 degrees around the Y-axis
    assembly = assembly.rotate((0, 0, 0), (0, 1, 0), -90)

    return assembly

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00670268/gpt_generated.stl")