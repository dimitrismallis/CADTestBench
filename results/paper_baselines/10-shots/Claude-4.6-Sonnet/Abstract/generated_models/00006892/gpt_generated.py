
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # Dimensions of the rectangular prism
    length = 150  # mm (long axis)
    width  = 40   # mm
    height = 40   # mm

    # Radius of the semi-circle cut (fits within the width/height)
    semi_radius = width / 2  # 20 mm

    # Create the long rectangular prism centered at origin
    prism = cq.Workplane("XY").box(length, width, height)

    # Create the semi-circle cutting tool:
    # Draw a half-circle profile on the XZ plane (cutting along the length)
    # The semi-circle is cut from the top face running along the full length
    cutter = (
        cq.Workplane("XZ")          # work in the XZ plane (length × height)
        .workplane(offset=-semi_radius)  # shift so the cut is centred in Y
        .moveTo(0, 0)
        .lineTo(-length / 2, 0)
        .lineTo(-length / 2, semi_radius)
        .threePointArc((0, semi_radius * 1.0), (length / 2, semi_radius))
        .lineTo(length / 2, 0)
        .close()
        .extrude(width)             # extrude through the full width
    )

    # Reposition cutter: the extrusion goes in +Y from offset=-semi_radius,
    # so it already spans the full width of the prism.
    # Subtract the cutter from the prism
    result = prism.cut(cutter)

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00006892/gpt_generated.stl")