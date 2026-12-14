
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main cylinder parameters
    outer_radius = 30      # mm
    height = 10            # mm

    # Hole parameters
    hole_diameter = 6      # mm
    hole_offset = 20       # mm - distance from center to hole centers

    # Create the main extruded circle (cylinder)
    result = (
        cq.Workplane("XY")
        .circle(outer_radius)
        .extrude(height)
    )

    # Add four small holes positioned in a square pattern
    result = (
        result
        .faces(">Z")
        .workplane()
        .rect(hole_offset * 2, hole_offset * 2, forConstruction=True)
        .vertices()
        .hole(hole_diameter)
    )

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00034243/gpt_generated.stl")