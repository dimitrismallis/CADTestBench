
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    square_size = 100.0     # side length of the large square
    thickness   = 5.0       # slight extrusion height

    # Right-triangle cutout dimensions (legs along +X and +Y from the corner)
    tri_leg_x = 45.0
    tri_leg_y = 35.0

    # --- Base solid: large square, slightly extruded ---
    base = cq.Workplane("XY").rect(square_size, square_size).extrude(thickness)

    # Bottom-right corner of the square in XY (since rect is centered at origin)
    x_br = square_size / 2.0
    y_br = -square_size / 2.0

    # --- Cutout: right triangle from bottom-right corner ---
    # Right angle corner at (x_br, y_br), legs extend left (−X) and up (+Y)
    tri_cut = (
        cq.Workplane("XY")
        .moveTo(x_br, y_br)
        .lineTo(x_br - tri_leg_x, y_br)      # along -X
        .lineTo(x_br, y_br + tri_leg_y)      # along +Y
        .close()
        .extrude(thickness, combine=False)
    )

    final_result = base.cut(tri_cut)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00673788/gpt_generated.stl")