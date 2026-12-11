
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    num_points = 5
    outer_radius = 30.0
    inner_radius = 12.0
    extrude_height = 10.0

    # Each point gets a slightly different angle offset to make vertices unique
    angle_offsets = [0.0, 3.0, -2.5, 4.0, -1.5]  # degrees, one per point

    # Build star polygon points
    # A 5-pointed star alternates between outer (tip) and inner (valley) vertices
    # Total vertices = 2 * num_points
    points = []
    base_angle_step = 360.0 / num_points  # 72 degrees between tips

    for i in range(num_points):
        # --- Outer (tip) vertex ---
        tip_angle_deg = -90.0 + i * base_angle_step + angle_offsets[i]
        tip_angle_rad = math.radians(tip_angle_deg)
        tip_x = outer_radius * math.cos(tip_angle_rad)
        tip_y = outer_radius * math.sin(tip_angle_rad)
        points.append((tip_x, tip_y))

        # --- Inner (valley) vertex ---
        # The valley sits halfway between this tip and the next tip,
        # but with a slight angular nudge derived from the current offset
        valley_angle_deg = tip_angle_deg + base_angle_step / 2.0 + angle_offsets[i] * 0.3
        valley_angle_rad = math.radians(valley_angle_deg)
        valley_x = inner_radius * math.cos(valley_angle_rad)
        valley_y = inner_radius * math.sin(valley_angle_rad)
        points.append((valley_x, valley_y))

    # Close the polygon by appending the first point
    closed_points = points + [points[0]]

    # --- Build the 2D wire using the Fluent API ---
    wire = cq.Workplane("XY")

    # Move to the first point
    wire = wire.moveTo(closed_points[0][0], closed_points[0][1])

    # Draw lines through all subsequent points
    for pt in closed_points[1:]:
        wire = wire.lineTo(pt[0], pt[1])

    # Close the wire explicitly
    wire = wire.close()

    # --- Extrude the star profile ---
    result = wire.extrude(extrude_height)

    # --- Add a subtle fillet to the top edges for a polished look ---
    result = result.faces(">Z").edges().fillet(0.8)

    return result


final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00681589/gpt_generated.stl")