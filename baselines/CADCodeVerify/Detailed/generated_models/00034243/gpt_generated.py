import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    main_diameter = 1.5
    main_radius = main_diameter / 2
    main_height = 0.1

    hole_diameter = 0.1124
    hole_radius = hole_diameter / 2
    padding = 0.041187

    # Calculate offset for holes (from center to each hole along X and Y)
    offset = (main_radius) - (hole_radius) - padding

    # Four positions in a square layout (before rotation)
    hole_positions = [
        ( offset,  offset),
        ( offset, -offset),
        (-offset,  offset),
        (-offset, -offset),
    ]

    # Rotate each position by 45 degrees to align the square diagonally
    angle_rad = math.radians(45)
    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)
    rotated_positions = [
        (
            x * cos_a - y * sin_a,
            x * sin_a + y * cos_a
        )
        for (x, y) in hole_positions
    ]

    # Create main cylinder
    result = (
        cq.Workplane("XY")
        .circle(main_radius)
        .extrude(main_height)
    )

    # Cut holes at rotated positions (through all)
    result = (
        result
        .faces(">Z").workplane()
        .pushPoints(rotated_positions)
        .hole(hole_diameter, main_height)
    )

    # Rotate the part 90° around Y axis
    result = result.rotate((0,0,0), (0,1,0), 90)

    # Center the part in 3D space: move so the center is at (0,0,0)
    result = result.translate((-main_height/2, 0, 0))

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00034243/gpt_generated.stl')