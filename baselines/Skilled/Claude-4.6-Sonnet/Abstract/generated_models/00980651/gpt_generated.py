
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    hex_diameter = 30.0      # Diameter of the hexagon (flat-to-flat)
    hex_height   = 20.0      # Height of the hexagonal prism

    # Cylinder radius slightly smaller than the hexagon's inscribed circle radius
    # Inscribed circle radius (flat-to-flat / 2) for a regular hexagon
    hex_inradius  = hex_diameter / 2          # flat-to-flat radius
    cyl_radius    = hex_inradius * 0.85       # slightly smaller
    cyl_height    = hex_height / 2            # half the hexagon height

    # --- Build the hexagonal prism ---
    hex_prism = (
        cq.Workplane("XY")
        .polygon(6, hex_diameter)             # regular hexagon, diameter = flat-to-flat
        .extrude(hex_height)
    )

    # --- Build the cylinder on top of the hexagon ---
    # The top face of the hex prism is at Z = hex_height
    cylinder = (
        hex_prism
        .faces(">Z")                          # select the top face
        .workplane()                          # new workplane at top face
        .circle(cyl_radius)                   # circle profile
        .extrude(cyl_height)                  # extrude upward by half hex height
    )

    final_result = cylinder
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00980651/gpt_generated.stl")