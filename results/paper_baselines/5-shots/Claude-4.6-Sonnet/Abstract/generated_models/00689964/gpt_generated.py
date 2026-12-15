
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Parameters
    hex_width_across_flats = 10  # mm, distance across flats of hexagon
    hex_height = 6               # mm, height of hexagonal head
    shaft_diameter = 6           # mm, diameter of the screw shaft
    shaft_length = 30            # mm, length of the screw shaft

    # Hexagonal head: extrude a regular hexagon
    hex_head = (
        cq.Workplane("XY")
        .polygon(6, hex_width_across_flats, circumscribed=False)
        .extrude(hex_height)
    )

    # Screw shaft: a cylinder extruded downward from the bottom of the hex head
    # The shaft starts at Z=0 and goes downward (negative Z)
    shaft = (
        cq.Workplane("XY")
        .circle(shaft_diameter / 2)
        .extrude(-shaft_length)
    )

    # Combine head and shaft
    result = hex_head.union(shaft)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00689964/gpt_generated.stl")