import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    col_width = 0.416667
    horiz_width = 0.083333
    height = 0.475
    hole_d = 0.1375

    # U-shape/table dimensions
    leg_height = height
    leg_width = col_width
    horiz_thickness = horiz_width
    horiz_length = 2 * col_width + horiz_width
    gap_between_legs = horiz_width
    depth = horiz_length  # Use the same as the width for a square footprint

    # Create the "U" shape as a single sketch and extrude
    u_sketch = (
        cq.Workplane("XY")
        .moveTo(-horiz_length/2, 0)
        .lineTo(-horiz_length/2, leg_height - horiz_thickness)
        .lineTo(-horiz_length/2 + leg_width, leg_height - horiz_thickness)
        .lineTo(-horiz_length/2 + leg_width, horiz_thickness)
        .lineTo(horiz_length/2 - leg_width, horiz_thickness)
        .lineTo(horiz_length/2 - leg_width, leg_height - horiz_thickness)
        .lineTo(horiz_length/2, leg_height - horiz_thickness)
        .lineTo(horiz_length/2, 0)
        .close()
    )
    u_shape = u_sketch.extrude(horiz_thickness)

    # Add the horizontal section (tabletop)
    tabletop = (
        cq.Workplane("XY")
        .box(horiz_length, horiz_thickness, horiz_thickness)
        .translate((0, horiz_thickness/2, leg_height - horiz_thickness/2))
    )

    # Combine U-shape and tabletop
    main_body = u_shape.union(tabletop)

    # Add a circular hole at the center of the horizontal surface
    result = (
        main_body
        .faces(">Z")
        .workplane(centerOption="CenterOfMass")
        .hole(hole_d)
    )

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00996001/gpt_generated.stl')