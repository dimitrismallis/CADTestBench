
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    disk_radius = 30.0       # radius of the main disk
    disk_height = 10.0       # height (thickness) of the disk

    hole_diameter = 6.0      # diameter of each small hole
    hole_pattern_radius = 20.0  # distance from center to each hole (square pattern)

    # Create the main disk by extruding a circle
    result = (
        cq.Workplane("XY")
        .circle(disk_radius)
        .extrude(disk_height)
    )

    # Define the four hole positions in a square pattern
    # Holes placed at (+/-hole_pattern_radius, +/-hole_pattern_radius)
    hole_positions = [
        ( hole_pattern_radius,  hole_pattern_radius),
        (-hole_pattern_radius,  hole_pattern_radius),
        (-hole_pattern_radius, -hole_pattern_radius),
        ( hole_pattern_radius, -hole_pattern_radius),
    ]

    # Drill the four holes through the disk
    result = (
        result
        .faces(">Z")
        .workplane()
        .pushPoints(hole_positions)
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00034243/gpt_generated.stl")