import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main rectangle dimensions
    main_length = 1.5
    main_width = 0.413793
    main_height = 0.031034

    # Cutout rectangle dimensions
    cutout_length = (main_length - 1.28276) / 2
    cutout_width = main_width - 0.31034
    fillet_radius = 0.025

    # X offset for cutouts (symmetrical along length, near each short edge)
    x_offset = (main_length / 2) - (cutout_length / 2)
    # Y offset for cutouts (symmetrical along width, near each long edge)
    y_offset = (main_width / 2) - (cutout_width / 2)

    # Create main plate
    plate = (
        cq.Workplane("XY")
        .rect(main_length, main_width)
        .extrude(main_height)
    )

    # Function to create a cutout sketch with fillet at two corners on one long edge
    def cutout_sketch(fillet_on_top=True):
        # Rectangle with two filleted corners on one long edge (top or bottom edge)
        s = (
            cq.Sketch()
            .segment((0, 0), (cutout_length, 0))
            .segment((cutout_length, 0), (cutout_length, cutout_width))
            .segment((cutout_length, cutout_width), (0, cutout_width))
            .segment((0, cutout_width), (0, 0))
            .assemble()
        )
        if fillet_on_top:
            # Fillet the two corners on the top edge (0,cutout_width) and (cutout_length,cutout_width)
            s = s.vertices(lambda v: math.isclose(v[1], cutout_width, abs_tol=1e-6)).fillet(fillet_radius)
        else:
            # Fillet the two corners on the bottom edge (0,0) and (cutout_length,0)
            s = s.vertices(lambda v: math.isclose(v[1], 0, abs_tol=1e-6)).fillet(fillet_radius)
        return s

    # Cut the four cutouts from the plate, symmetrically placed near each edge
    for x_sign in [+1, -1]:
        for y_sign in [+1, -1]:
            fillet_on_top = y_sign > 0  # Top edge if y_sign > 0, bottom edge if y_sign < 0
            plate = (
                plate.faces(">Z")
                .workplane(centerOption="CenterOfMass")
                .transformed(offset=(x_sign * x_offset, y_sign * y_offset, 0))
                .placeSketch(cutout_sketch(fillet_on_top=fillet_on_top))
                .cutBlind(-main_height)
            )

    return plate

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00998088/gpt_generated.stl')