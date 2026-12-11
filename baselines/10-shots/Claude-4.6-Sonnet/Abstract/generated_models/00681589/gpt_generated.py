
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Star parameters
    num_points = 5
    outer_radii = [20, 21, 19, 22, 20]   # slightly different outer radii per tip
    inner_radii = [9, 8, 10, 8.5, 9.5]  # slightly different inner radii per valley
    extrude_height = 15

    # Build star vertices by alternating outer (tip) and inner (valley) points
    # Each tip and valley gets a slightly varied radius to create unique angles
    points = []
    total_verts = num_points * 2  # 10 vertices total (5 tips + 5 valleys)

    for i in range(total_verts):
        # Angle for each vertex, starting from top (90 degrees)
        angle_deg = 90 + i * (360.0 / total_verts)
        angle_rad = math.radians(angle_deg)

        if i % 2 == 0:
            # Outer tip vertex
            tip_index = i // 2
            r = outer_radii[tip_index % num_points]
        else:
            # Inner valley vertex
            valley_index = i // 2
            r = inner_radii[valley_index % num_points]

        x = r * math.cos(angle_rad)
        y = r * math.sin(angle_rad)
        points.append((x, y))

    # Close the polygon by appending the first point
    points.append(points[0])

    # Create the star shape using a polyline and extrude
    result = (
        cq.Workplane("XY")
        .polyline(points)
        .close()
        .extrude(extrude_height)
    )

    # Add a small fillet to the top edges for a polished look
    result = result.edges(">Z").fillet(1.0)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00681589/gpt_generated.stl")