import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Box dimensions
    length = 1.5
    width = 0.52105
    height = 0.15789

    # Semi-circle diameter calculation
    semi_d = (length / 2) + 2 * 0.067116  # ≈ 1.701232
    semi_radius = semi_d / 2

    # Create the base box, centered at origin
    box = cq.Workplane("XY").box(length, width, height, centered=True)

    # The semi-circular cutout will be along the center of the +Y face (long face)
    # The center of the semi-circle is at (0, width/2, 0)
    # The semi-circle is extruded through the entire height of the box

    # Create the semi-circle profile on the XZ plane at y=width/2
    semi_circle_profile = (
        cq.Workplane("XZ", origin=(0, width/2, 0))
        .moveTo(-semi_radius, 0)
        .threePointArc((0, semi_radius), (semi_radius, 0))
        .lineTo(semi_radius, -height)
        .lineTo(-semi_radius, -height)
        .close()
    )

    # Extrude the semi-circle profile through the width of the box (centered on Y)
    semi_circle_cut = semi_circle_profile.extrude(width, both=False)

    # Cut the semi-circle from the box
    result = box.cut(semi_circle_cut)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00006892/gpt_generated.stl')