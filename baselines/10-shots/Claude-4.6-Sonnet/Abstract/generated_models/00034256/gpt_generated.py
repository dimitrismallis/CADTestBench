
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions
    outer_width = 60.0      # Overall outer width of the U
    outer_height = 50.0     # Height of the U arms
    wall_thickness = 8.0    # Thickness of the U walls and bottom
    depth = 20.0            # Extrusion depth

    # Closing plate dimensions (wider than the U)
    plate_width = outer_width + 20.0   # Wider than the U
    plate_height = wall_thickness       # Same as wall thickness for the closing bar

    inner_width = outer_width - 2 * wall_thickness
    inner_height = outer_height - wall_thickness  # Open top

    # Build the U-shape profile using a closed wire / polyline
    # The U-shape consists of:
    #   - Outer rectangle minus inner cutout (open at top)
    # We'll draw it as a closed polygon

    # Points for the U-shape (closed polygon, counter-clockwise):
    # Start at bottom-left of outer shape, go around outer boundary,
    # then cut inner channel

    half_outer = outer_width / 2.0
    half_plate = plate_width / 2.0

    # The U-shape profile (filled U):
    # Outer boundary (bottom to top, left side, across top-left, down inner left,
    # across inner bottom, up inner right, across top-right, down right side, across bottom)

    # We'll create the U body and the closing plate separately, then union them

    # --- U-shaped body ---
    # Draw as a closed 2D profile
    u_points = [
        (-half_outer, 0),                          # bottom-left outer
        (-half_outer, outer_height),               # top-left outer
        (-half_outer + wall_thickness, outer_height),  # top-left inner
        (-half_outer + wall_thickness, wall_thickness),# inner bottom-left
        (half_outer - wall_thickness, wall_thickness), # inner bottom-right
        (half_outer - wall_thickness, outer_height),   # top-right inner
        (half_outer, outer_height),                # top-right outer
        (half_outer, 0),                           # bottom-right outer
    ]

    u_shape = (
        cq.Workplane("XY")
        .polyline(u_points)
        .close()
        .extrude(depth)
    )

    # --- Closing plate (wider rectangle at the top, closing the open end) ---
    # Positioned at the top of the U arms
    plate_points = [
        (-half_plate, outer_height),
        (-half_plate, outer_height + plate_height),
        (half_plate, outer_height + plate_height),
        (half_plate, outer_height),
    ]

    closing_plate = (
        cq.Workplane("XY")
        .polyline(plate_points)
        .close()
        .extrude(depth)
    )

    # --- Combine U-shape and closing plate ---
    result = u_shape.union(closing_plate)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00034256/gpt_generated.stl")