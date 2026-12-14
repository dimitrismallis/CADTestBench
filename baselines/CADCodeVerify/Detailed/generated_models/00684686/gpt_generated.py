import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Plate dimensions
    plate_length = 0.231564
    plate_width = 0.028954
    plate_height = 0.926255

    # Hole dimensions (approximately 1/4th the plate's length, about half its height)
    hole_length = plate_length / 4  # 0.057891
    hole_height = plate_height / 2  # 0.4631275

    # Small gap from the bottom edge
    bottom_gap = 0.005463

    # The bottom face of the plate is at Z = -plate_height/2 (since box is centered)
    # Place the hole so it is near one edge (bottom), with a small gap
    hole_center_x = 0  # Centered along X
    hole_center_y = 0  # Centered along Y
    # Z position: bottom face + bottom_gap + half hole height
    hole_center_z = -plate_height/2 + bottom_gap + hole_height/2

    # Create the plate
    plate = (
        cq.Workplane("XY")
        .box(plate_length, plate_width, plate_height)
        .faces(">Z")
        .workplane(centerOption="ProjectedOrigin")
        .center(hole_center_x, hole_center_y)
        .transformed(offset=(0, 0, -plate_height/2 + bottom_gap + hole_height/2))
        .rect(hole_length, plate_width)
        .cutBlind(-hole_height)
    )

    # Translate the part as requested
    plate = plate.translate((-0.050509, -0.014477, 0.286873))

    return plate

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00684686/gpt_generated.stl')