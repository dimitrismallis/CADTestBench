
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main plate dimensions
    plate_length = 0.231564   # X direction
    plate_width  = 0.028954   # Y direction
    plate_height = 0.926255   # Z direction

    # Hole dimensions
    hole_length = 0.12897     # X direction (~1/4 of plate... roughly half, as given)
    hole_height = 0.479215    # Z direction

    # Gap between bottom of hole and bottom of plate
    gap = 0.005463

    # Create the main plate centered at origin
    plate = (
        cq.Workplane("XY")
        .box(plate_length, plate_width, plate_height)
    )

    # The hole is positioned at the bottom of the plate.
    # Plate bottom is at Z = -plate_height/2
    # Hole bottom is at Z = -plate_height/2 + gap
    # Hole center Z = -plate_height/2 + gap + hole_height/2
    hole_center_z = -plate_height / 2.0 + gap + hole_height / 2.0

    # Hole is centered in X (centered on the plate)
    # Cut through full Y width
    hole = (
        cq.Workplane("XY")
        .workplane(offset=hole_center_z)
        .center(0, 0)
        .rect(hole_length, plate_width + 1.0)  # cut through full width in Y
        .extrude(hole_height / 2.0, both=True)
    )

    # Subtract hole from plate
    result = plate.cut(hole)

    # Translate the entire part
    tx, ty, tz = -0.050509, -0.014477, 0.286873
    result = result.translate((tx, ty, tz))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00684686/gpt_generated.stl")