import sys, os
import math
import cadquery as cq

def create_cad() -> cq.Workplane:
    def create_trapezoid_sketch(base, top, height):
        """
        Create a right trapezoid (vertical sides) with base at y=0, top at y=height.
        Centered on X axis.
        """
        points = [
            (-base/2, 0),      # bottom left
            (base/2, 0),       # bottom right
            (top/2, height),   # top right
            (-top/2, height),  # top left
        ]
        return cq.Sketch().polygon(points)

    # First trapezoid parameters
    base1 = 1.11043
    top1 = 0.55953
    height1 = 0.625913
    width1 = 1.0011

    # Second trapezoid parameters
    base2 = 1.27908
    top2 = 0.619642
    height2 = 0.75
    width2 = 0.201835

    # Create first trapezoidal prism
    s1 = create_trapezoid_sketch(base1, top1, height1)
    prism1 = cq.Workplane("XY").placeSketch(s1).extrude(width1)

    # Create second trapezoidal prism
    s2 = create_trapezoid_sketch(base2, top2, height2)
    prism2 = cq.Workplane("XY").placeSketch(s2).extrude(width2)

    # Attach the second (larger, thinner) prism to the right (+X) side of the first prism
    # Align the left face of prism2 with the right face of prism1
    # Both are centered in Z (height), so align bottoms (z=0)
    # Both are centered in Y (width), so align at y=0

    # The right face of prism1 is at x = base1/2, and its width is width1
    # The left face of prism2 is at x = -base2/2, and its width is width2
    # Attach prism2 to the +Y face of prism1 (side face, not front/back)
    # So, move prism2 in Y by (width1/2 + width2/2) to attach to the side

    x_offset = 0
    y_offset = (width1 / 2) + (width2 / 2)
    z_offset = 0

    prism2_moved = prism2.translate((x_offset, y_offset, z_offset))

    result = prism1.union(prism2_moved)

    return result

final_result = create_cad()
cq.exporters.export(final_result, 'experiments/gpt41_reactimage_cadcodeverify_detailed/generation_20260302_145010/generated_models/00523882/gpt_generated.stl')