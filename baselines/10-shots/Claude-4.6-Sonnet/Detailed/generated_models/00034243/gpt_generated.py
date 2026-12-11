
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main cylinder dimensions
    main_diameter = 1.5
    main_radius = main_diameter / 2  # 0.75
    height = 0.1

    # Hole dimensions
    hole_diameter = 0.1124
    hole_radius = hole_diameter / 2  # 0.0562

    # Offset calculation: half main radius - half hole diameter - padding
    padding = 0.041187
    offset = main_radius / 2 - hole_radius - padding
    # offset = 0.375 - 0.0562 - 0.041187 = 0.277613

    # Create main cylinder
    main_cyl = (
        cq.Workplane("XY")
        .circle(main_radius)
        .extrude(height)
    )

    # Create four holes positioned symmetrically in a square layout
    # The holes are at (+/-offset, +/-offset) before 45-degree rotation
    # After 45-degree rotation, they align diagonally
    hole_positions_before_rotation = [
        (offset, offset),
        (-offset, offset),
        (-offset, -offset),
        (offset, -offset),
    ]

    # Apply 45-degree rotation to each position
    angle_rad = math.radians(45)
    cos45 = math.cos(angle_rad)
    sin45 = math.sin(angle_rad)

    hole_positions = []
    for x, y in hole_positions_before_rotation:
        rx = x * cos45 - y * sin45
        ry = x * sin45 + y * cos45
        hole_positions.append((rx, ry))

    # Add holes to the main cylinder
    result = main_cyl
    for (hx, hy) in hole_positions:
        result = (
            result
            .faces(">Z").workplane()
            .center(hx, hy)
            .circle(hole_radius)
            .cutThruAll()
        )

    # Rotate 90 degrees around Y-axis
    result = result.rotate((0, 0, 0), (0, 1, 0), 90)

    # Adjust position to center properly in 3D space
    # After rotating 90 degrees around Y, the cylinder's axis is along X
    # The cylinder height (0.1) is now along X, center it at X=0
    result = result.translate((-height / 2, 0, 0))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00034243/gpt_generated.stl")