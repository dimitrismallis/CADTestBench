import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Base rectangle dimensions
    length = 0.00875    # X direction
    width = 0.74801     # Y direction
    height = 0.03125    # Z direction

    # Cutout dimensions and position
    cutout_length = length / 4         # along X (1/4th of length)
    cutout_width = width * 0.15        # arbitrary small width along Y
    cutout_height = height * 0.8       # most of the height, but not all

    # Position cutout near one long edge (bottom right)
    cutout_center_x = (length/2) - (cutout_length/2) - 0.0005  # near right edge, small inset
    cutout_center_y = (width/2) - (cutout_width/2) - 0.0005    # near top edge, small inset
    cutout_center_z = 0  # centered in Z

    # Create base box (centered)
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Create the cutout box
    cutout = (
        cq.Workplane("XY")
        .center(cutout_center_x, cutout_center_y)
        .box(cutout_length, cutout_width, cutout_height, centered=True)
    )

    # Subtract the cutout from the base
    result = base.cut(cutout)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00997068/gpt_generated.stl')