import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    rect_length = 60
    rect_width = 20
    rect_thickness = 4
    cyl_radius = 4
    cyl_spacing = 2  # space between the two cylinders (edge to edge)
    cyl_offset = 3   # distance from the rectangle's short edge to cylinder center

    # Create the base rectangle
    base = (
        cq.Workplane("XY")
        .rect(rect_length, rect_width)
        .extrude(rect_thickness)
    )

    # Calculate Y positions for the two cylinders (centered on width)
    cyl_y1 = - (cyl_radius + cyl_spacing/2)
    cyl_y2 = (cyl_radius + cyl_spacing/2)

    # X position: place cylinders on one end (left, at -rect_length/2 + cyl_offset + cyl_radius)
    cyl_x = -rect_length/2 + cyl_offset + cyl_radius

    # Create the two cylinders as one object, extruded to the same height as the base
    cylinders = (
        cq.Workplane("XY")
        .pushPoints([(cyl_x, cyl_y1), (cyl_x, cyl_y2)])
        .circle(cyl_radius)
        .extrude(rect_thickness)
    )

    # Combine base and cylinders
    result = base.union(cylinders)
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00986814/gpt_generated.stl')