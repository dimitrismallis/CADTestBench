import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters for a symmetric 5-pointed star
    num_points = 5
    outer_radius = 0.07722659
    inner_radius = 0.031  # Chosen to give a classic star shape
    height = 0.0634998086654784
    scale_factor = 9.711714302145034

    points = []
    angle_step = math.pi / num_points  # 36 degrees per step (10 points: outer/inner alternating)
    for i in range(num_points * 2):
        angle = i * angle_step - math.pi / 2  # Start at the top
        r = outer_radius if i % 2 == 0 else inner_radius
        x = r * math.cos(angle)
        y = r * math.sin(angle)
        points.append((x, y))
    points.append(points[0])  # Close the polyline

    wp = cq.Workplane("XY").polyline(points).close().extrude(height)
    scaled = wp.val().scale(scale_factor)
    return cq.Workplane("XY").newObject([scaled])

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00681589/gpt_generated.stl')