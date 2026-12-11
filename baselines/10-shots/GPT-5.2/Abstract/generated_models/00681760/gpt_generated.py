
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm) ---
    # Base rectangle (sketch in XY)
    rect_len = 80.0   # larger side of rectangle (X direction)
    rect_wid = 40.0   # smaller side of rectangle (Y direction)

    # Isosceles trapezium attached to the rectangle along one of its larger edges
    trap_long = rect_len   # longer parallel side equals the rectangle's larger side
    trap_short = 50.0      # smaller parallel side (attached to rectangle)
    trap_height = 30.0     # distance between the parallel sides (extends outward from rectangle)

    # Extrusion height (large amount)
    extrude_h = 120.0

    # --- Build 2D profile: rectangle + attached trapezium ---
    # Place rectangle centered at origin.
    # Attach trapezium to the rectangle's +Y long edge (y = +rect_wid/2),
    # with its short base coincident with that edge.
    y_attach = rect_wid / 2.0

    # Trapezium points (counter-clockwise)
    # Short base on y = y_attach, long base on y = y_attach + trap_height
    p1 = (-trap_short / 2.0, y_attach)                    # short base left
    p2 = ( trap_short / 2.0, y_attach)                    # short base right
    p3 = ( trap_long  / 2.0, y_attach + trap_height)      # long base right
    p4 = (-trap_long  / 2.0, y_attach + trap_height)      # long base left

    profile = (
        cq.Workplane("XY")
        .rect(rect_len, rect_wid)
        .polyline([p1, p2, p3, p4]).close()
    )

    # --- Extrude the combined sketch ---
    final_result = profile.extrude(extrude_h)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00681760/gpt_generated.stl")