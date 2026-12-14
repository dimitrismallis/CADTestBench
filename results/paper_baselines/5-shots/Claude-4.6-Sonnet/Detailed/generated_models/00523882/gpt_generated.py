
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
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

    def make_right_trapezoid(base, top, height, width):
        """
        Create a right trapezoidal prism.
        Right trapezoid: one vertical side (right angle at bottom-left and top-left),
        slanted on the right side.
        Vertices (in XY plane):
          (0, 0) - bottom left
          (base, 0) - bottom right
          (top, height) - top right (slanted)
          (0, height) - top left (vertical side)
        Extruded along Z axis by width.
        """
        pts = [
            (0, 0),
            (base, 0),
            (top, height),
            (0, height),
        ]
        result = (
            cq.Workplane("XY")
            .polyline(pts)
            .close()
            .extrude(width)
        )
        return result

    # Create first trapezoid
    trap1 = make_right_trapezoid(base1, top1, height1, width1)

    # Create second trapezoid
    trap2 = make_right_trapezoid(base2, top2, height2, width2)

    # Attach the second trapezoid to one side of the first trapezoid.
    # The first trapezoid occupies:
    #   X: [0, base1], Y: [0, height1], Z: [0, width1]
    #
    # We attach the second trapezoid to the left face (X=0 face) of the first trapezoid.
    # The second trapezoid needs to be rotated so its extrusion direction aligns with X axis,
    # and positioned so it sits flush against the left face (X=0) of the first trapezoid.
    #
    # Strategy:
    # - Rotate trap2 by 90 degrees around Y axis so its extrusion (Z) becomes X direction
    # - After rotation around Y by 90 deg: Z->X, X->-Z (new coords)
    #   Original trap2 Z range [0, width2] -> new X range [0, width2]
    #   Original trap2 X range [0, base2] -> new Z range [0, -base2]
    #   Original trap2 Y range [0, height2] -> new Y range [0, height2]
    #
    # We want the second trapezoid to be on the left side (negative X) of the first trapezoid.
    # So we rotate by -90 degrees around Y: Z->-X, X->Z
    #   Original trap2 Z range [0, width2] -> new X range [0, -width2]
    #   Original trap2 X range [0, base2] -> new Z range [0, base2]
    #   Original trap2 Y range [0, height2] -> new Y range [0, height2]
    #
    # After rotation by -90 deg around Y:
    #   new_x = z_orig, new_y = y_orig, new_z = -x_orig  (for rotation by +90 around Y)
    #   Actually let's use rotation matrix:
    #   Ry(-90): [cos(-90) 0 sin(-90); 0 1 0; -sin(-90) 0 cos(-90)]
    #          = [0 0 -1; 0 1 0; 1 0 0]
    #   So: new_x = -z_orig, new_y = y_orig, new_z = x_orig
    #
    # After Ry(-90):
    #

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet_detailed/generation_20260222_232533/generated_models/00523882/gpt_generated.stl")