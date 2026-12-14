
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    # Cylinder 1 (top)
    cyl1_height = 0.248985
    cyl1_diameter = 0.192096
    cyl1_radius = cyl1_diameter / 2

    # Cylinder 2 (middle)
    cyl2_height = 0.220645
    cyl2_diameter = 0.13302
    cyl2_radius = cyl2_diameter / 2

    # Cylinder 3 (bottom)
    cyl3_height = 0.070261
    cyl3_diameter = 0.250707
    cyl3_radius = cyl3_diameter / 2

    # Central cutout
    cut_height = 0.539891
    cut_diameter = 0.098666
    cut_radius = cut_diameter / 2

    # Build the assembly from bottom to top along Z axis
    # Cylinder 3 sits at the bottom: Z from 0 to cyl3_height
    # Cylinder 2 sits on top of cylinder 3: Z from cyl3_height to cyl3_height + cyl2_height
    # Cylinder 1 sits on top of cylinder 2: Z from cyl3_height + cyl2_height to total height

    z_cyl3_bottom = 0
    z_cyl3_top = cyl3_height
    z_cyl2_bottom = z_cyl3_top
    z_cyl2_top = z_cyl2_bottom + cyl2_height
    z_cyl1_bottom = z_cyl2_top
    z_cyl1_top = z_cyl1_bottom + cyl1_height

    # Create cylinder 3 (bottom, largest diameter)
    cyl3 = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl3_bottom)
        .circle(cyl3_radius)
        .extrude(cyl3_height)
    )

    # Create cylinder 2 (middle, smallest diameter)
    cyl2 = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl2_bottom)
        .circle(cyl2_radius)
        .extrude(cyl2_height)
    )

    # Create cylinder 1 (top, medium diameter)
    cyl1 = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl1_bottom)
        .circle(cyl1_radius)
        .extrude(cyl1_height)
    )

    # Union all three cylinders
    assembly = cyl3.union(cyl2).union(cyl1)

    # Create the central cutout cylinder spanning the full height
    cutout = (
        cq.Workplane("XY")
        .workplane(offset=z_cyl3_bottom)
        .circle(cut_radius)
        .extrude(cut_height)
    )

    # Subtract the cutout from the assembly
    final_result = assembly.cut(cutout)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00003763/gpt_generated.stl")