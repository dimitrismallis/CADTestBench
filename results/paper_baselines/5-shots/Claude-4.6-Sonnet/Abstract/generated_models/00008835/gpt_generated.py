
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Define square dimensions and extrusion height
    square_size = 50  # 50mm x 50mm square
    extrusion_height = 200  # Extensive extrusion of 200mm

    # Create the square profile on the XY plane and extrude it extensively
    result = (
        cq.Workplane("XY")
        .rect(square_size, square_size)   # Draw a 50mm x 50mm square
        .extrude(extrusion_height)         # Extrude extensively to 200mm height
    )

    # Add chamfer to the bottom edges for a clean base
    result = result.edges("<Z").chamfer(2)

    # Add a fillet to the top edges for a polished finish
    result = result.edges(">Z").fillet(3)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00008835/gpt_generated.stl")