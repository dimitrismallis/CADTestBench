
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # --- First right trapezoid ---
    # A right trapezoid has two right angles on one side (the vertical leg)
    # Dimensions for the first trapezoid
    b1_bottom = 40.0   # bottom base length
    b1_top    = 25.0   # top base length
    h1        = 30.0   # height of the trapezoid cross-section
    ext1      = 20.0   # extrusion depth

    # Vertices of the first right trapezoid (right angles at bottom-left and top-left)
    # Bottom-left: (0, 0), Bottom-right: (b1_bottom, 0)
    # Top-left:    (0, h1), Top-right:   (b1_top, h1)
    pts1 = [
        (0,        0),
        (b1_bottom, 0),
        (b1_top,   h1),
        (0,        h1),
    ]

    shape1 = (
        cq.Workplane("XY")
        .polyline(pts1)
        .close()
        .extrude(ext1)
    )

    # --- Second right trapezoid ---
    # Slightly larger cross-section, substantially less extruded
    b2_bottom = 48.0   # bottom base (slightly larger)
    b2_top    = 31.0   # top base (slightly larger)
    h2        = 36.0   # height (slightly larger)
    ext2      = 6.0    # extrusion depth (substantially less)

    # Attach the second shape to the back face of the first shape.
    # The first shape is extruded along +Z from Z=0 to Z=ext1.
    # The back face of shape1 is at Y=0 (the left/vertical side in XY, extruded in Z).
    # We'll attach the second trapezoid to the face at Y=0, extending in -Y direction.
    # The second trapezoid is centered vertically relative to the first.

    # Center the second trapezoid relative to the first along Z
    z_offset = (ext1 - ext2) / 2.0  # center it along the extrusion axis
    # Center it along the height axis (X direction here, since we rotate)
    x_offset = (b1_bottom - b2_bottom) / 2.0  # slight offset to center horizontally

    # Place the second trapezoid on the Y=0 face, extending in -Y direction
    # We'll build it in the XZ plane (face at Y=0)
    pts2 = [
        (x_offset,              z_offset),
        (x_offset + b2_bottom,  z_offset),
        (x_offset + b2_top,     z_offset + h2),
        (x_offset,              z_offset + h2),
    ]

    shape2 = (
        cq.Workplane("XZ")
        .polyline(pts2)
        .close()
        .extrude(ext2)   # extrudes in -Y direction from Y=0
    )

    # Combine both shapes
    result = shape1.union(shape2)
    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00523882/gpt_generated.stl")