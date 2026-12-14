
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (mm / degrees) ---
    bottom_width = 80.0          # longer base
    top_width = 40.0             # shorter base
    base_angle_deg = 70.0        # base angle of the isosceles trapezium
    thickness = 4.0              # "small amount" extrusion

    # Compute trapezium height from base angle and half-difference in base widths
    # For an isosceles trapezium: horizontal inset per side = (bottom - top)/2
    inset = (bottom_width - top_width) / 2.0
    base_angle = math.radians(base_angle_deg)
    height = inset * math.tan(base_angle)

    # Define 2D points (centered about X=0, with bottom base on y=0)
    pts = [
        (-bottom_width / 2.0, 0.0),
        ( bottom_width / 2.0, 0.0),
        ( top_width / 2.0,    height),
        (-top_width / 2.0,    height),
    ]

    # Sketch and extrude
    result = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(thickness)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00999141/gpt_generated.stl")