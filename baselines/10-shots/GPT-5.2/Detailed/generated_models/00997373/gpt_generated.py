
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 1.5
    width = 0.016304
    height = 1.22283

    hole_d = 0.130435
    hole_r = hole_d / 2.0

    # Hole layout
    first_hole_x_from_left = 0.433378
    hole_pitch_z = 0.195652
    hole_count = 3

    # "Towards one side" along the height direction -> offset in Z from bottom.
    # Not specified numerically; place the first hole one pitch above the bottom.
    first_hole_z_from_bottom = hole_pitch_z

    # Build base solid (centered at origin by default)
    base = cq.Workplane("XY").box(length, width, height, centered=True)

    # Compute hole centers in the YZ workplane on the top face.
    # Using top face workplane: X points right, Y points up on that plane corresponds to model +Y;
    # but we will explicitly provide (x, y) where y maps to model +Y in that workplane.
    # We'll instead cut along -Z, so positions are in X-Y of the top face.
    # To align holes along height (Z), we need a workplane where the 2D sketch axes include Z.
    # Use the front face (">Y"), whose workplane axes are X (horizontal) and Z (vertical).
    left_edge_x = -length / 2.0
    bottom_edge_z = -height / 2.0

    hole_x = left_edge_x + first_hole_x_from_left
    hole_zs = [bottom_edge_z + first_hole_z_from_bottom + i * hole_pitch_z for i in range(hole_count)]

    # Cut holes through the width (Y direction) and centered in width (Y=0)
    result = (
        base
        .faces(">Y").workplane(centerOption="CenterOfMass")  # sketch in X-Z, cut along Y
        .pushPoints([(hole_x, z) for z in hole_zs])
        .hole(hole_d)  # through-all in CadQuery
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00997373/gpt_generated.stl")