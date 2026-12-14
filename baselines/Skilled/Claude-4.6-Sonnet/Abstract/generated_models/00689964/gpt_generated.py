
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- Parameters ---
    hex_width_across_flats = 10.0   # Width across flats of the hexagon head
    hex_height             = 5.0    # Height (thickness) of the hex head
    shaft_diameter         = 6.0    # Diameter of the screw shaft
    shaft_length           = 20.0   # Length of the screw shaft

    # --- Hexagonal Head ---
    # A regular hexagon: polygon() uses the circumradius (vertex-to-center distance)
    # For a given width across flats (W), circumradius R = W / sqrt(3)
    hex_circumradius = hex_width_across_flats / math.sqrt(3)

    hex_head = (
        cq.Workplane("XY")
        .polygon(6, hex_circumradius * 2)   # polygon takes diameter = 2 * circumradius
        .extrude(hex_height)
    )

    # --- Screw Shaft ---
    # The shaft starts at the bottom face of the hex head (Z=0) and extends downward
    shaft = (
        cq.Workplane("XY")
        .circle(shaft_diameter / 2)
        .extrude(-shaft_length)             # extrude downward (negative Z)
    )

    # --- Combine head and shaft ---
    final_result = hex_head.union(shaft)

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_abstract/generation_20260224_112729/generated_models/00689964/gpt_generated.stl")