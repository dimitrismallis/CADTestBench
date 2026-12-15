
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions for the main rectangular plate
    plate_length = 120.0   # long dimension
    plate_width  = 40.0    # short dimension
    plate_height = 6.0     # small extrusion height

    # Dimensions for the square cutouts
    sq_size   = 12.0   # side length of each square cutout
    sq_radius = 2.5    # fillet radius on the square corners
    margin    = 4.0    # inset from the plate edges to the square centre

    # Create the base rectangular plate
    plate = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)
        .extrude(plate_height)
    )

    # Helper: centre coordinates of the two cutout squares.
    # They sit at the two corners along the longer (X) edges.
    # Corner 1: (+X, +Y)  Corner 2: (-X, -Y)
    half_l = plate_length / 2.0
    half_w = plate_width  / 2.0

    cx1, cy1 =  (half_l - margin - sq_size / 2.0),  (half_w - margin - sq_size / 2.0)
    cx2, cy2 = -(half_l - margin - sq_size / 2.0), -(half_w - margin - sq_size / 2.0)

    # Cut the first square (with rounded corners) from the top face
    plate = (
        plate
        .faces(">Z").workplane()
        .center(cx1, cy1)
        .rect(sq_size, sq_size)
        .cutBlind(-plate_height)          # cut all the way through
    )

    # Fillet the vertical edges of the first cutout
    # (select edges that are near the cutout centre and vertical)
    plate = (
        plate
        .faces(">Z").workplane()
        .center(cx1, cy1)
        .rect(sq_size, sq_size)
        .cutBlind(0)                      # no-op; just to reset centre
    )

    # Re-approach: build cutouts as rounded-rect solids and subtract them
    # Reset and rebuild cleanly
    plate = (
        cq.Workplane("XY")
        .rect(plate_length, plate_width)
        .extrude(plate_height)
    )

    def rounded_square_cutout(wp, cx, cy, size, radius, depth):
        """Subtract a rounded-corner square from workplane wp at (cx, cy)."""
        cutter = (
            cq.Workplane("XY")
            .workplane(offset=depth)          # top surface of plate
            .center(cx, cy)
            .rect(size, size)
            .extrude(depth)                   # extrude downward via cut direction
        )
        # Fillet the four vertical edges of the cutter box
        cutter = cutter.edges("|Z").fillet(radius)
        return wp.cut(cutter)

    plate = rounded_square_cutout(plate, cx1, cy1, sq_size, sq_radius, plate_height)
    plate = rounded_square_cutout(plate, cx2, cy2, sq_size, sq_radius, plate_height)

    return plate

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00998088/gpt_generated.stl")