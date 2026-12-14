
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Parameters (mm)
    head_flat_to_flat = 12.0   # hex head size across flats
    head_height = 5.0          # hex head thickness
    shank_diameter = 6.0       # bolt/screw shank diameter
    shank_length = 25.0        # length protruding from underside of head

    # Build hex head (extruded upward from XY plane)
    head = (
        cq.Workplane("XY")
        .polygon(6, head_flat_to_flat)  # regular hexagon; size is across flats in CadQuery
        .extrude(head_height)
    )

    # Add cylindrical shank centered in the hex, extruded downward from the bottom face
    screw = (
        head
        .faces("<Z").workplane()
        .circle(shank_diameter / 2.0)
        .extrude(-shank_length)  # outward from underside to resemble a bolt
    )

    final_result = screw
    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/gpt52_agnostic_kshot/generation_20260217_120224/generated_models/00689964/gpt_generated.stl")