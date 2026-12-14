
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Hexagonal prism parameters
    side_length = 1.5       # Length of each side of the hexagon
    height = 0.016238       # Extrusion height

    # A regular hexagon with side length s has a circumradius (vertex-to-center) = s
    # CadQuery's polygon() takes number of sides and diameter (circumscribed circle diameter)
    circumradius = side_length
    diameter = 2 * circumradius  # diameter of circumscribed circle

    final_result = (
        cq.Workplane("XY")
        .polygon(6, diameter)
        .extrude(height)
    )

    return final_result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_skilled_sonnet_detailed/generation_20260222_232431/generated_models/00009823/gpt_generated.stl")