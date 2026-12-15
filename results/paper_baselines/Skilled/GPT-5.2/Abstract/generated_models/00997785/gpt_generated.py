
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters ---
    hex_flat_to_flat = 60.0   # across flats (distance between opposite sides)
    hex_height = 20.0

    square_size = 30.0        # side length
    square_height = 15.0

    # Rotate square so its edges are not parallel to any hex edge.
    # A regular hex has edges at 0, 60, 120... degrees; 45° avoids parallelism.
    square_rotation_deg = 45.0

    # Convert hex across-flats to the polygon "diameter" parameter used by polygon()
    # polygon(n, diameter) uses the circumscribed circle diameter (across vertices).
    # For a regular hex: across_flats = sqrt(3) * R, where R is circumradius.
    # So vertex_diameter = 2R = 2 * across_flats / sqrt(3)
    hex_vertex_diameter = 2.0 * hex_flat_to_flat / math.sqrt(3.0)

    # --- Build model ---
    base = (
        cq.Workplane("XY")
        .polygon(6, hex_vertex_diameter)
        .extrude(hex_height)
    )

    top = (
        base
        .faces(">Z").workplane(centerOption="CenterOfMass")
        .transformed(rotate=cq.Vector(0, 0, square_rotation_deg))
        .rect(square_size, square_size)
        .extrude(square_height)
    )

    final_result = top
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled/generation_20260217_113152/generated_models/00997785/gpt_generated.stl")