
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions
    length = 0.333015
    width = 0.908225
    height = 0.006055

    cut_size = 0.090822  # square cutout size (x and y)
    cut_depth = height   # full-depth cut

    # Base plate
    plate = cq.Workplane("XY").box(length, width, height, centered=True)

    # Corner cutout center offsets (so the cut squares sit exactly in the corners)
    x_off = length / 2.0 - cut_size / 2.0
    y_off = width  / 2.0 - cut_size / 2.0
    corner_pts = [(-x_off, -y_off), (-x_off, y_off), (x_off, -y_off), (x_off, y_off)]

    # Cut four square pockets from the top face, through the full thickness
    result = (
        plate
        .faces(">Z").workplane()
        .pushPoints(corner_pts)
        .rect(cut_size, cut_size)
        .cutBlind(-cut_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00670274/gpt_generated.stl")