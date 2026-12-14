
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    rect_len = 90.0   # X direction (longer edge)
    rect_wid = 45.0   # Y direction
    thickness = 20.0  # extrusion in +Z

    # Semi-hexagon length along the rectangle long edge (2/3 of rectangle length)
    semi_hex_len = (2.0 / 3.0) * rect_len  # along X

    # Define a "semi-hexagon" as a 6-sided polygon where one long edge lies on the rectangle's long edge.
    # We'll attach it to the top long edge of the rectangle (y = +rect_wid/2),
    # starting at the left end of the rectangle (x = -rect_len/2).
    #
    # Geometry construction:
    # - Base (attached) edge: from x0 to x1 at y = y_top, length = semi_hex_len
    # - Then 4 more edges forming a "roof" above the rectangle, returning to the start.
    x0 = -rect_len / 2.0
    x1 = x0 + semi_hex_len
    y_top = rect_wid / 2.0

    # Height of the semi-hexagon above the rectangle
    h = rect_wid * 0.55

    # Inset from ends to create the angled sides
    inset = semi_hex_len * 0.18

    # Points of the semi-hexagon (6 vertices), ordered CCW
    p0 = (x0, y_top)                         # start of attached long edge
    p1 = (x1, y_top)                         # end of attached long edge
    p2 = (x1 - inset, y_top + 0.55 * h)      # up-left
    p3 = (x0 + semi_hex_len / 2.0, y_top + h)  # top peak
    p4 = (x0 + inset, y_top + 0.55 * h)      # down-left
    p5 = (x0, y_top + 0.20 * h)              # return near start (keeps 6 sides)

    # --- Build 2D profile and extrude ---
    profile = (
        cq.Workplane("XY")
        # Base rectangle sketch
        .rect(rect_len, rect_wid)
        # Add semi-hexagon attached to the rectangle's top long edge
        .moveTo(*p0)
        .lineTo(*p1)
        .lineTo(*p2)
        .lineTo(*p3)
        .lineTo(*p4)
        .lineTo(*p5)
        .close()
    )

    final_result = profile.extrude(thickness)
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00996368/gpt_generated.stl")