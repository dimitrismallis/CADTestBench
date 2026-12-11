
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    plate_size = 60.0      # Square plate side length
    plate_thickness = 4.0  # Slight extrusion of the square plate
    corner_hole_d = 4.0    # Diameter of corner holes
    corner_margin = 8.0    # Distance from edge to corner hole center

    cyl_outer_r = 12.0     # Outer radius of hollow cylinder
    cyl_inner_r = 8.0      # Inner radius of hollow cylinder
    cyl_height = 30.0      # Height of hollow cylinder (extends through plate)

    # --- Square plate with corner holes ---
    plate = (
        cq.Workplane("XY")
        .box(plate_size, plate_size, plate_thickness)
        # Add four corner holes on the top face
        .faces(">Z").workplane()
        .rect(plate_size - 2 * corner_margin, plate_size - 2 * corner_margin, forConstruction=True)
        .vertices()
        .hole(corner_hole_d)
    )

    # --- Hollow cylinder centered at origin, extending through the plate ---
    # Center the cylinder vertically so it passes through the plate
    hollow_cylinder = (
        cq.Workplane("XY")
        .workplane(offset=-cyl_height / 2)
        .circle(cyl_outer_r)
        .circle(cyl_inner_r)
        .extrude(cyl_height)
    )

    # Combine plate and hollow cylinder
    result = plate.union(hollow_cylinder)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00983173/gpt_generated.stl")