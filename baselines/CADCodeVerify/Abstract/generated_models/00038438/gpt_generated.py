import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    side_length = 20   # length of each side of the rhombus
    angle_deg = 60     # one of the angles (not 90°)
    thickness = 5      # extrusion height

    # Calculate the coordinates of the rhombus vertices
    angle_rad = math.radians(angle_deg)
    x1, y1 = 0, 0
    x2, y2 = side_length, 0
    x3 = x2 + side_length * math.cos(angle_rad), y2 + side_length * math.sin(angle_rad)
    x4 = x1 + side_length * math.cos(angle_rad), y1 + side_length * math.sin(angle_rad)

    points = [(x1, y1), (x2, y2), x3, x4]

    # Create the rhombus and extrude it
    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(thickness)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00038438/gpt_generated.stl')