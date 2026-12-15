
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Ring parameters
    outer_radius = 20.0   # outer radius of the ring
    ring_width = 3.0      # small width of the ring
    inner_radius = outer_radius - ring_width
    ring_thickness = 2.0  # height/thickness of the ring

    # Small hole parameters
    hole_diameter = 1.5   # smaller than ring_width (3.0)
    hole_radius = hole_diameter / 2.0

    # Position holes in a triangular formation along the ring centerline
    hole_circle_radius = (outer_radius + inner_radius) / 2.0  # midpoint of ring width

    # Three holes at 120° apart, forming a triangle
    angles = [90, 210, 330]  # degrees

    # Create the ring (annular cylinder)
    ring = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(ring_thickness)
    )

    # Drill three small holes through the ring at triangular positions
    for angle_deg in angles:
        angle_rad = math.radians(angle_deg)
        x = hole_circle_radius * math.cos(angle_rad)
        y = hole_circle_radius * math.sin(angle_rad)

        ring = (
            ring
            .faces(">Z")
            .workplane()
            .pushPoints([(x, y)])
            .circle(hole_radius)
            .cutThruAll()
        )

    return ring

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00521000/gpt_generated.stl")