import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    def create_star_points(outer_radius, inner_radius, n_points):
        """
        Generate points for a symmetric star polygon.
        """
        points = []
        angle_step = math.pi / n_points
        base_angle = -math.pi / 2  # Start at top

        for i in range(2 * n_points):
            # Alternate between outer and inner radius
            r = outer_radius if i % 2 == 0 else inner_radius
            angle = base_angle + i * angle_step
            x = r * math.cos(angle)
            y = r * math.sin(angle)
            points.append((x, y))
        return points

    outer_radius = 20
    inner_radius = 8
    n_points = 5
    height = 5

    star_pts = create_star_points(outer_radius, inner_radius, n_points)

    s = (
        cq.Sketch()
        .polygon(star_pts)
    )

    result = (
        cq.Workplane("XY")
        .placeSketch(s)
        .extrude(height)
    )
    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_abstract/generation_20260302_145044/generated_models/00681589/gpt_generated.stl')