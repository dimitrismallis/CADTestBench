
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Main prism dimensions
    length = 1.0
    width = 0.1
    height = 1.25
    extrude_depth = 0.01  # slight extrusion

    # Hole dimensions
    hole_length = 0.5
    hole_width = 0.1      # matches prism width (through hole)
    hole_height = 0.075

    # Hole positioning
    bottom_padding = 0.25

    # Create the main rectangular prism
    main_prism = (
        cq.Workplane("XY")
        .box(length, width, height)
    )

    # Create the rectangular hole (as a box to subtract)
    # The hole is centered horizontally (X=0) and positioned near the bottom
    # Bottom of prism is at Z = -height/2
    # Bottom of hole is at Z = -height/2 + bottom_padding
    # Center of hole in Z = -height/2 + bottom_padding + hole_height/2
    hole_z_center = -height / 2 + bottom_padding + hole_height / 2

    hole = (
        cq.Workplane("XY")
        .center(0, 0)
        .box(hole_length, hole_width, hole_height)
        .translate((0, 0, hole_z_center))
    )

    # Subtract the hole from the main prism
    result = main_prism.cut(hole)

    # Translate slightly for better positioning and visualization
    result = result.translate((0.5, 0.05, 0.625))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00521025/gpt_generated.stl")