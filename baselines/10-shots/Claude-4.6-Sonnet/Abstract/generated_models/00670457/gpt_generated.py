
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    rect_length = 100  # long dimension of rectangle
    rect_width = 30    # short dimension of rectangle (= base of trapezoid)
    extrude_depth = 10 # extrusion thickness

    # Trapezoid dimensions
    trap_base = rect_width   # base of trapezoid = short edge of rectangle = 30
    trap_top = 15            # top (shorter parallel side) of isosceles trapezoid
    trap_height = 25         # height of trapezoid

    # We'll build the combined 2D profile in the XY plane.
    # The rectangle occupies x: [0, rect_length], y: [0, rect_width]
    # The trapezoid is attached to the left short edge (x=0), extending in -x direction.
    #
    # Rectangle corners (going around):
    #   (0, 0) -> (rect_length, 0) -> (rect_length, rect_width) -> (0, rect_width)
    #
    # Trapezoid attached at x=0, base from (0,0) to (0, rect_width):
    #   The trapezoid extends to the left (negative x direction).
    #   Isosceles trapezoid top is centered on the base:
    #   top goes from (−trap_height, (rect_width − trap_top)/2)
    #              to (−trap_height, (rect_width + trap_top)/2)

    offset = (rect_width - trap_top) / 2  # = 7.5

    # Combined polygon vertices (counter-clockwise):
    pts = [
        (0, 0),                                          # bottom-left of rectangle / bottom of trap base
        (rect_length, 0),                                # bottom-right of rectangle
        (rect_length, rect_width),                       # top-right of rectangle
        (0, rect_width),                                 # top-left of rectangle / top of trap base
        (-trap_height, rect_width - offset),             # top of trapezoid top edge
        (-trap_height, offset),                          # bottom of trapezoid top edge
    ]

    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(extrude_depth)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00670457/gpt_generated.stl")