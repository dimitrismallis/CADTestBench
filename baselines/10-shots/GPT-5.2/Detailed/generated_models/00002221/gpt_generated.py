
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Dimensions (units as provided)
    length = 0.0625   # along X (short dimension)
    width  = 0.75     # elongated edge along Y
    height = 0.0034   # thickness

    # "Floor" plate: lies in XY, thickness along +Z (centered about Z=0 by default)
    floor = cq.Workplane("XY").box(length, width, height)

    # "Wall" plate: same size, rotated up to be perpendicular to floor.
    # Rotate about X so the plate's normal becomes +Y (i.e., it lies in XZ).
    wall = (
        cq.Workplane("XY")
        .box(length, width, height)
        .rotate((0, 0, 0), (1, 0, 0), 90)
    )

    # Align so they meet along the elongated edge (the edge spanning the full "width").
    # After rotation:
    # - floor spans Y = [-width/2, +width/2], Z = [-height/2, +height/2]
    # - wall  spans Z = [-width/2, +width/2], Y = [-height/2, +height/2]
    # Shift wall so its Y-range becomes [0, height] while floor's top is at Z=+height/2.
    # This makes them touch along the line at Y=0, Z=+height/2, spanning the full width.
    wall = wall.translate((0, height / 2.0, height / 2.0))

    final_result = floor.union(wall)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt_KSHOT/generation_20260228_165209/generated_models/00002221/gpt_generated.stl")