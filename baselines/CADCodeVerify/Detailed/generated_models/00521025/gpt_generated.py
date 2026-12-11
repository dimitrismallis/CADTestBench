import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad()-> cq.Workplane:
    # Main prism dimensions
    length = 1.0
    width = 0.1
    height = 1.25

    # Slight extrusion amount (interpreted as a small top feature)
    extra_extrude = 0.05

    # Hole dimensions
    hole_length = 0.5
    hole_width = 0.1
    hole_height = 0.075
    hole_bottom_padding = 0.25

    # Create main prism
    prism = cq.Workplane("XY").box(length, width, height, centered=True)

    # Slightly extrude the top face
    prism = (
        prism
        .faces(">Z")
        .workplane()
        .rect(length, width)
        .extrude(extra_extrude)
    )

    # Position for the hole: centered in X and Y, bottom at Z = -height/2 + hole_bottom_padding
    hole_center_z = -height/2 + hole_bottom_padding + hole_height/2

    # Make the hole pass completely through the narrow face (Y direction)
    result = (
        prism
        .faces(">Z")
        .workplane(origin=(0, 0, -extra_extrude))  # back to original top
        .center(0, hole_center_z - height/2)
        .rect(hole_length, hole_height)
        .cutThruAll()
    )

    # Translate for better visualization
    result = result.translate((0, 0, 0.5))

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00521025/gpt_generated.stl')