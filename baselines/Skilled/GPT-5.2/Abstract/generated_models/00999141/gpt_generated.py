
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    thickness = 3.0          # plate thickness (small amount)
    bottom_w = 80.0          # bottom base width
    top_w = 40.0             # top base width
    base_angle_deg = 70.0    # base angle of the isosceles trapezium (approx 70°)

    # --- Derived geometry ---
    # For an isosceles trapezoid with bases parallel to X axis:
    # horizontal offset per side = (bottom_w - top_w)/2
    dx = (bottom_w - top_w) / 2.0
    # height from base angle: tan(angle) = height / dx
    height = dx * math.tan(math.radians(base_angle_deg))

    # Define vertices (counter-clockwise), centered about X=0
    p1 = (-bottom_w / 2.0, 0.0)
    p2 = ( bottom_w / 2.0, 0.0)
    p3 = ( top_w / 2.0,  height)
    p4 = (-top_w / 2.0,  height)

    # --- Model ---
    final_result = (
        cq.Workplane("XY")
        .polyline([p1, p2, p3, p4])
        .close()
        .extrude(thickness)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00999141/gpt_generated.stl")