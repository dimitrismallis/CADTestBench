
import cadquery as cq

import sys, os
import math
import numpy as np
import cadquery as cq

def create_cad() -> cq.Workplane:
    # U-shape dimensions
    outer_width  = 60   # total outer width
    outer_height = 70   # total outer height
    thickness    = 10   # wall thickness
    extrude_depth = 8   # extrusion depth

    # Build the U-shape as a closed 2-D profile using a polyline.
    # The U opens upward; the bottom bar and two side arms form the shape.
    #
    # Vertices (counter-clockwise, starting at bottom-left outer corner):
    #
    #  (0, outer_height)          (outer_width, outer_height)
    #        |                            |
    #  (0, 0) ---- bottom ---- (outer_width, 0)
    #
    # Inner cut-out removes the top-centre, leaving two upward arms.

    half_w = outer_width / 2

    pts = [
        # outer contour (CCW)
        (0,           0),
        (outer_width, 0),
        (outer_width, outer_height),
        (outer_width - thickness, outer_height),
        (outer_width - thickness, thickness),
        (thickness,   thickness),
        (thickness,   outer_height),
        (0,           outer_height),
        (0,           0),          # close
    ]

    result = (
        cq.Workplane("XY")
        .moveTo(*pts[0])
        .polyline(pts[1:])
        .close()
        .extrude(extrude_depth)
    )

    # Centre the object on the origin for a nicer default view
    result = result.translate((-half_w, -outer_height / 2, -extrude_depth / 2))

    return result

final_result = create_cad()

cq.exporters.export(final_result, "experiments/claude_agnostic_kshot_sonnet/generation_20260221_165625/generated_models/00672098/gpt_generated.stl")