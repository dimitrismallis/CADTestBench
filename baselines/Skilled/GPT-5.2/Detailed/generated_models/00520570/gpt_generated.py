
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # --- Parameters (given in meters; CadQuery uses mm by default) ---
    m_to_mm = 1000.0

    base_w = 0.767871 * m_to_mm     # bottom width (X direction in sketch)
    top_w  = 1.04978  * m_to_mm     # top width
    trap_h = 0.576632 * m_to_mm     # trapezoid height (Y direction in sketch)
    length = 0.012814 * m_to_mm     # extrusion length (Z after orientation)

    # Half-dimensions
    b2 = base_w / 2.0
    t2 = top_w / 2.0
    h2 = trap_h / 2.0

    # Isosceles trapezoid points, centered about origin in 2D:
    # bottom edge at y=-h/2, top edge at y=+h/2
    pts = [
        (-b2, -h2),
        ( b2, -h2),
        ( t2,  h2),
        (-t2,  h2),
    ]

    # Create trapezoid prism (extrude along +Z from the sketch plane)
    solid = (
        cq.Workplane("XY")
        .polyline(pts).close()
        .extrude(length, centered=True)
    )

    # Orientation:
    # - The prompt mentions "rotated for proper orientation" but does not specify axes/angles.
    #   A common "stand up" orientation is rotating 90° about X so the trapezoid height goes to Z.
    #   Adjust these rotations if your target coordinate system differs.
    solid = solid.rotate((0, 0, 0), (1, 0, 0), 90)

    # Additional translation adjustments:
    # - Not specified numerically in the prompt; leaving as parameters for easy editing.
    tx_mm, ty_mm, tz_mm = 0.0, 0.0, 0.0
    solid = solid.translate((tx_mm, ty_mm, tz_mm))

    final_result = solid
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_skilled_detailed/generation_20260225_155710/generated_models/00520570/gpt_generated.stl")